from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import os
from PIL import Image
import io
from openai import OpenAI
from config import SILICONFLOW_API_KEY, SILICONFLOW_API_BASE, SILICONFLOW_MODEL_NAME
import json
from datetime import datetime
import sqlite3

# 创建Flask应用实例
app = Flask(__name__)

# 启用CORS，确保跨域请求正常
CORS(app)

# 设置上传文件夹
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 设置数据库路径
DB_PATH = os.path.join('logs', 'logs.db')
os.makedirs('logs', exist_ok=True)

# 初始化SQLite数据库
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建日志表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        system TEXT NOT NULL,
        user TEXT NOT NULL,
        response TEXT NOT NULL,
        datetime TEXT NOT NULL,
        model TEXT NOT NULL,
        mode TEXT NOT NULL
    )
    ''')
    
    conn.commit()
    conn.close()

# 初始化数据库
init_db()

# 初始化OpenAI客户端（用于调用硅基流动API）
client = OpenAI(
    api_key=SILICONFLOW_API_KEY,
    base_url=SILICONFLOW_API_BASE
)

@app.route('/')
def index():
    """提供前端HTML页面"""
    return send_from_directory('.', 'index.html')

@app.route('/logs')
def logs_page():
    """提供日志查询HTML页面"""
    return send_from_directory('.', 'logs.html')

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """按时间范围查询日志列表"""
    try:
        # 获取查询参数
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'error': '缺少开始时间或结束时间参数'}), 400
        
        # 连接数据库
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # 执行查询，按时间倒序排序
        cursor.execute('''
        SELECT * FROM logs 
        WHERE datetime BETWEEN ? AND ? 
        ORDER BY datetime DESC
        ''', (start_date, end_date))
        
        logs = cursor.fetchall()
        print(f"查询到 {len(logs)} 条日志")
        
        # 转换为JSON格式
        logs_json = []
        for log in logs:
            logs_json.append({
                'id': log[0],
                'system': log[1],
                'user': log[2],
                'response': log[3],
                'datetime': log[4],
                'model': log[5],
                'mode': log[6]
            })
        
        conn.close()
        return jsonify(logs_json)
    except Exception as e:
        print(f"查询日志失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs/<int:log_id>', methods=['GET'])
def get_log_detail(log_id):
    """获取特定ID的日志详情"""
    try:
        # 连接数据库
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # 执行查询
        cursor.execute('SELECT * FROM logs WHERE id = ?', (log_id,))
        log = cursor.fetchone()
        
        if not log:
            return jsonify({'error': '日志不存在'}), 404
        
        # 转换为JSON格式
        log_json = {
            'id': log[0],
            'system': log[1],
            'user': log[2],
            'response': log[3],
            'datetime': log[4],
            'model': log[5],
            'mode': log[6]
        }
        
        conn.close()
        return jsonify(log_json)
    except Exception as e:
        print(f"获取日志详情失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/recent-systems', methods=['GET'])
def get_recent_systems():
    """获取最近使用的system设置"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # 查询最近的system设置，去重并按时间倒序排序
        cursor.execute('''
        SELECT DISTINCT system, datetime, id FROM logs
        GROUP BY system
        ORDER BY MAX(datetime) DESC
        LIMIT 3
        ''')
        
        logs = cursor.fetchall()
        print(f"从数据库读取到 {len(logs)} 条唯一的system设置")
        
        # 转换为所需的格式
        recent_systems = []
        for log in logs:
            recent_systems.append({
                'system': log[0],
                'datetime': log[1],
                'id': log[2]
            })
        
        # 按时间倒序排序（确保顺序正确）
        recent_systems.sort(key=lambda x: x['datetime'], reverse=True)
        
        print(f"返回 {len(recent_systems)} 个最近的system设置")
        for system in recent_systems:
            print(f"  - {system['system'][:50]}...")
        
        conn.close()
        return jsonify(recent_systems)
    except Exception as e:
        print(f"获取最近system设置失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])

@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """处理图片上传和问题输入，调用硅基流动API进行分析"""
    try:
        # 获取请求参数
        mode = request.form.get('mode', 'text')
        question = request.form.get('question')
        ai_background = request.form.get('ai_background', '')
        
        print(f"接收到请求：")
        print(f"  mode: {mode}")
        print(f"  question: {question[:100]}...")
        print(f"  ai_background: {ai_background[:100]}...")
        
        # 检查请求中是否包含问题
        if not question:
            return jsonify({'error': '未提供问题'}), 400
        
        # 设置默认AI背景
        default_background = "你是一名IT系统工程师，擅长解决各种技术问题。"
        system_prompt = ai_background if ai_background else default_background
        
        print(f"最终使用的系统提示：{system_prompt[:100]}...")
        
        # 构建消息列表，包含系统提示
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]
        
        # 根据模式处理请求
        if mode == 'text':
            # 纯文字模式
            messages.append({
                "role": "user",
                "content": question
            })
        else:
            # 图片模式
            # 检查请求中是否包含图片
            if 'images' not in request.files:
                return jsonify({'error': '未提供图片'}), 400
            
            # 获取所有图片文件
            image_files = request.files.getlist('images')
            
            # 验证图片数量（最多9张）
            if len(image_files) == 0:
                return jsonify({'error': '未提供图片'}), 400
            
            # 构建用户消息内容
            user_content = [
                {
                    "type": "text",
                    "text": question
                }
            ]
            
            # 验证图片文件类型并转换为base64编码
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
            
            for i, image_file in enumerate(image_files):
                # 验证图片文件类型
                if '.' not in image_file.filename or \
                   image_file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
                    return jsonify({'error': '不支持的图片格式'}), 400
                
                # 保存图片到本地uploads目录
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                original_filename = os.path.basename(image_file.filename)
                file_extension = original_filename.rsplit('.', 1)[1].lower()
                saved_filename = f"{timestamp}_{i+1}.{file_extension}"
                saved_path = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
                
                # 保存图片
                image_file.seek(0)  # 确保文件指针在开始位置
                image_file.save(saved_path)
                print(f"图片已保存到: {saved_path}")
                
                # 读取图片并转换为base64编码
                image = Image.open(saved_path)
                buffered = io.BytesIO()
                
                # 根据原始图片格式保存
                image_format = image.format.lower() if image.format else 'png'
                image.save(buffered, format=image_format)
                img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
                
                # 构建base64图片URL
                img_base64 = f"data:image/{image_format};base64,{img_str}"
                
                # 添加图片到用户消息内容
                user_content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": img_base64
                    }
                })
            
            # 添加图片和问题到消息列表
            messages.append({
                "role": "user",
                "content": user_content
            })
        
        # 根据模式选择不同的模型
        if mode == 'image':
            # 图片模式使用GLM-4.1V-9B-Thinking模型
            model_name = "THUDM/GLM-4.1V-9B-Thinking"
        else:
            # 文字模式使用默认模型
            model_name = SILICONFLOW_MODEL_NAME
        
        # 调用硅基流动API进行分析
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_tokens=2048,
            temperature=0.7
        )
        
        # 提取响应结果
        if response.choices and len(response.choices) > 0:
            result = response.choices[0].message.content
        else:
            result = "API返回结果为空"
        print(f"API响应结果: {result}")
        
        # 记录日志到SQLite数据库
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # 准备日志数据
            log_entry = (
                system_prompt,
                question,
                result,
                datetime.now().isoformat(),
                model_name,  # 使用实际使用的模型名称
                mode
            )
            print(f"准备写入日志条目: {system_prompt[:50]}...")
            
            # 插入日志到数据库
            cursor.execute('''
            INSERT INTO logs (system, user, response, datetime, model, mode)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', log_entry)
            
            conn.commit()
            print(f"日志已成功写入SQLite数据库，ID: {cursor.lastrowid}")
            
            conn.close()
            log_status = "success"
        except Exception as log_error:
            print(f"日志保存失败: {log_error}")
            import traceback
            traceback.print_exc()
            log_status = "error"
        
        return jsonify({'result': result, 'log_status': log_status})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)