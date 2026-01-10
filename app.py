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

# 设置日志存储路径
LOGS_DIR = 'logs'
os.makedirs(LOGS_DIR, exist_ok=True)

# 创建Flask应用实例
app = Flask(__name__)

# 启用CORS，确保跨域请求正常
CORS(app)

# 设置上传文件夹
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 初始化OpenAI客户端（用于调用硅基流动API）
client = OpenAI(
    api_key=SILICONFLOW_API_KEY,
    base_url=SILICONFLOW_API_BASE
)

@app.route('/')
def index():
    """提供前端HTML页面"""
    return send_from_directory('.', 'index.html')

@app.route('/api/recent-systems', methods=['GET'])
def get_recent_systems():
    """获取最近使用的system设置"""
    try:
        log_filename = os.path.join(LOGS_DIR, "logs.json")
        
        if not os.path.exists(log_filename):
            print("日志文件不存在")
            return jsonify([])
        
        # 读取日志文件
        with open(log_filename, 'r', encoding='utf-8') as f:
            logs = json.load(f)
        
        print(f"读取到 {len(logs)} 条日志")
        
        # 提取唯一的system设置，并按时间倒序排序
        system_map = {}
        for log in logs:
            # 检查日志是否包含必要字段
            if 'system' not in log or 'datetime' not in log:
                print("日志缺少必要字段")
                continue
            
            system = log['system']
            # 只保留最近的使用记录
            if system not in system_map or log['datetime'] > system_map[system]['datetime']:
                system_map[system] = {
                    'system': system,
                    'datetime': log['datetime'],
                    'id': log.get('id', 0)
                }
        
        print(f"去重后得到 {len(system_map)} 个唯一的system设置")
        
        # 将字典转换为列表，并按时间倒序排序
        recent_systems = list(system_map.values())
        recent_systems.sort(key=lambda x: x['datetime'], reverse=True)
        
        # 只返回最近3个
        recent_systems = recent_systems[:3]
        
        print(f"返回 {len(recent_systems)} 个最近的system设置")
        for system in recent_systems:
            print(f"  - {system['system'][:50]}...")
        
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
            
            for image_file in image_files:
                # 验证图片文件类型
                if '.' not in image_file.filename or \
                   image_file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
                    return jsonify({'error': '不支持的图片格式'}), 400
                
                # 读取图片并转换为base64编码
                image = Image.open(image_file)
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
        
        # 记录日志到同一个JSON文件
        try:
            # 固定日志文件名
            log_filename = os.path.join(LOGS_DIR, "logs.json")
            print(f"准备写入日志到: {log_filename}")
            
            # 读取现有日志或创建新数组
            logs = []
            if os.path.exists(log_filename):
                try:
                    with open(log_filename, 'r', encoding='utf-8') as f:
                        logs = json.load(f)
                    print(f"成功读取现有日志，共 {len(logs)} 条")
                except json.JSONDecodeError as e:
                    print(f"读取日志文件失败，JSON解析错误: {e}，将创建新的日志文件")
                    logs = []
            
            # 生成新的日志ID
            new_id = 1
            if logs:
                # 找到当前最大ID并加1，处理没有id字段的旧日志
                max_id = 0
                for log in logs:
                    if "id" in log and log["id"] > max_id:
                        max_id = log["id"]
                new_id = max_id + 1
                print(f"当前最大日志ID: {max_id}，新日志ID: {new_id}")
            
            # 准备日志数据，包含ID
            log_entry = {
                "id": new_id,
                "system": system_prompt,
                "user": question,
                "response": result,
                "datetime": datetime.now().isoformat(),
                "model": model_name,  # 使用实际使用的模型名称
                "mode": mode
            }
            print(f"准备写入日志条目: {log_entry['system'][:50]}...")
            
            # 添加新日志
            logs.append(log_entry)
            print(f"日志条目已添加到列表")
            
            # 写入JSON文件
            with open(log_filename, 'w', encoding='utf-8') as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)
            
            print(f"日志已成功写入: {log_filename}")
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