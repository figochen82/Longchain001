from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import os
from PIL import Image
import io
from openai import OpenAI
from config import (
    SILICONFLOW_API_KEY, SILICONFLOW_API_BASE, SILICONFLOW_MODEL_NAME,
    ARK_API_KEY, ARK_API_BASE, ARK_MODEL_NAME, ARK_MODEL_NAME_VISION,
    DIFY_API_KEY, DIFY_API_BASE, DIFY_CHAT_ENDPOINT
)
import json
from datetime import datetime
import sqlite3
import requests

# 导入RAG服务
from rag_service import rag_service

# 测试dify API连接
print("=== 测试dify API连接 ===")
print(f"API密钥: {DIFY_API_KEY}")
print(f"API基础URL: {DIFY_API_BASE}")
print(f"API端点: {DIFY_CHAT_ENDPOINT}")

# 创建Flask应用实例
app = Flask(__name__)

# 启用CORS，确保跨域请求正常
CORS(app)

# 设置上传文件夹
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 设置文件嵌入文件夹
FILE_EMBEDDINGS_FOLDER = 'file_embeddings'
os.makedirs(FILE_EMBEDDINGS_FOLDER, exist_ok=True)

# 设置数据库路径
DB_PATH = os.path.join('logs', 'logs.db')
os.makedirs('logs', exist_ok=True)

# 测试dify API连接的路由
@app.route('/api/test-dify', methods=['GET'])
def test_dify_api():
    """测试dify API连接"""
    try:
        print("=== 开始测试dify API连接 ===")
        
        # 构建完整URL
        url = f"{DIFY_API_BASE}{DIFY_CHAT_ENDPOINT}"
        
        # 设置请求头
        headers = {
            "Authorization": f"Bearer {DIFY_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # 构建测试请求体
        payload = {
            "inputs": {},
            "query": "Hello, this is a test message",
            "response_mode": "streaming",
            "conversation_id": "",
            "user": "test-user-001",
            "files": []
        }
        
        print(f"测试URL: {url}")
        print(f"请求头: {headers}")
        print(f"请求体: {json.dumps(payload, ensure_ascii=False)}")
        
        # 发送测试请求，设置较短的超时时间
        response = requests.post(url, headers=headers, json=payload, timeout=30, stream=True)
        
        print(f"HTTP状态码: {response.status_code}")
        
        # 解析流式响应
        result = {
            'events': [],
            'messages': [],
            'answer': ''
        }
        
        # 处理流式响应
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                print(f"响应行: {line}")
                
                # 检查是否是data行
                if line.startswith('data: '):
                    data = line[6:].strip()
                    try:
                        event_data = json.loads(data)
                        result['events'].append(event_data)
                        
                        # 提取消息内容
                        if event_data['event'] == 'message':
                            answer_part = event_data.get('data', {}).get('answer', '')
                            if answer_part:
                                result['messages'].append(answer_part)
                                result['answer'] += answer_part
                    except json.JSONDecodeError as e:
                        print(f"解析JSON失败: {e}")
        
        print("=== dify API测试结果 ===")
        print(f"连接状态: {'成功' if response.status_code == 200 else '失败'}")
        print(f"事件数量: {len(result['events'])}")
        print(f"消息内容: {result['answer']}")
        
        return jsonify({
            'status': 'success' if response.status_code == 200 else 'error',
            'status_code': response.status_code,
            'response': result
        })
        
    except requests.exceptions.ReadTimeout as e:
        print(f"测试dify API失败: 请求超时")
        print(f"错误信息: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'请求超时: {str(e)}'
        }), 500
        
    except requests.exceptions.ConnectionError as e:
        print(f"测试dify API失败: 连接失败")
        print(f"错误信息: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'连接失败: {str(e)}'
        }), 500
        
    except requests.exceptions.HTTPError as e:
        print(f"测试dify API失败: HTTP错误")
        print(f"错误信息: {str(e)}")
        return jsonify({
            'status': 'error',
            'status_code': e.response.status_code,
            'message': f'HTTP错误: {str(e)}',
            'response': e.response.text
        }), 500
        
    except Exception as e:
        print(f"测试dify API失败: 其他错误")
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'其他错误: {str(e)}'
        }), 500
    finally:
        print("=== dify API测试结束 ===")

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

@app.route('/upload')
def upload_page():
    """提供文件上传HTML页面"""
    return send_from_directory('.', 'upload.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'error': '没有文件上传'}), 400
        
        file = request.files['file']
        
        # 检查文件名是否为空
        if file.filename == '':
            return jsonify({'error': '文件名不能为空'}), 400
        
        # 检查文件类型
        allowed_extensions = {'txt', 'pdf', 'md'}
        if '.' not in file.filename or \
           file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({'error': '只支持txt、pdf和md文件'}), 400
        
        # 保存文件到file_embeddings文件夹
        import uuid
        import shutil
        
        # 生成唯一的文件名
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(FILE_EMBEDDINGS_FOLDER, unique_filename)
        
        # 保存文件
        file.save(file_path)
        print(f"文件已保存到: {file_path}")
        
        # 将文件添加到RAG向量存储
        print("开始将文件添加到向量存储...")
        rag_result = rag_service.add_document_to_vector_store(file_path)
        print(f"RAG处理结果: {rag_result}")
        
        return jsonify({
            'message': '文件上传成功',
            'filename': file.filename,
            'saved_filename': unique_filename,
            'rag_processing': rag_result
        }), 200
    except Exception as e:
        print(f"文件上传失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/files', methods=['GET'])
def get_files():
    """获取已上传的文件列表"""
    try:
        files = []
        
        # 遍历file_embeddings文件夹中的文件
        for filename in os.listdir(FILE_EMBEDDINGS_FOLDER):
            file_path = os.path.join(FILE_EMBEDDINGS_FOLDER, filename)
            
            # 检查是否是文件
            if os.path.isfile(file_path):
                # 获取文件信息
                file_stats = os.stat(file_path)
                
                files.append({
                    'id': filename.split('.')[0],  # 使用文件名（不含扩展名）作为ID
                    'name': filename,  # 这里可以改为原始文件名，但我们只保存了唯一文件名
                    'size': file_stats.st_size,
                    'upload_time': datetime.fromtimestamp(file_stats.st_mtime).isoformat()
                })
        
        # 按上传时间倒序排序
        files.sort(key=lambda x: x['upload_time'], reverse=True)
        
        return jsonify(files), 200
    except Exception as e:
        print(f"获取文件列表失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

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

# 火山引擎API调用功能
def call_ark_api(messages, model=ARK_MODEL_NAME):
    """调用火山引擎ARK API，支持文字和图片输入"""
    try:
        if not ARK_API_KEY:
            return "错误：未配置火山引擎ARK API密钥"
        
        url = f"{ARK_API_BASE}/chat/completions"
        headers = {
            "Authorization": f"Bearer {ARK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # 按照官方curl示例构建payload，与提供的curl命令完全一致
        # 注：虽然curl命令中stream为true，但考虑到当前代码结构，我们使用非流式输出
        # 这样可以保持与现有代码的兼容性，同时确保其他参数与curl命令一致
        payload = {
            "model": model,
            "stream": False,  # 使用非流式输出，与现有代码兼容
            "stream_options": {"include_usage": True},  # 按照官方示例添加
            "messages": messages
            # 移除max_tokens和temperature，使用官方默认值
        }
        
        print(f"调用火山引擎API: {url}")
        print(f"模型: {model}")
        print(f"消息数量: {len(messages)}")
        print(f"请求头: {headers}")
        print(f"请求体: {json.dumps(payload, ensure_ascii=False)[:500]}...")
        
        # 增加超时时间到60秒，并添加重试机制
        import time
        max_retries = 2
        retry_delay = 5
        
        response = None
        for attempt in range(max_retries + 1):
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=120)  # 增加超时到120秒
                response.raise_for_status()
                print(f"第 {attempt + 1} 次请求成功")
                break
            except requests.exceptions.ReadTimeout as e:
                if attempt < max_retries:
                    print(f"第 {attempt + 1} 次请求超时，{retry_delay} 秒后重试...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    print(f"所有重试均失败，请求超时")
                    raise e
            except requests.exceptions.RequestException as e:
                print(f"第 {attempt + 1} 次请求失败: {e}")
                if attempt < max_retries:
                    print(f"{retry_delay} 秒后重试...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    raise e
        
        # 处理响应
        result = response.json()
        print(f"火山引擎API响应: {json.dumps(result, ensure_ascii=False)[:500]}...")
        
        if result.get('choices') and len(result['choices']) > 0:
            return result['choices'][0]['message']['content']
        else:
            error_msg = result.get('error', {})
            return f"API返回结果格式不正确: {error_msg.get('message', json.dumps(result, ensure_ascii=False))}"
            
    except requests.exceptions.ReadTimeout:
        return f"火山引擎API调用出错: 请求超时（已重试{max_retries}次）"
    except requests.exceptions.ConnectionError:
        return f"火山引擎API调用出错: 连接失败，请检查网络连接"
    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP错误: {e.response.status_code}"
        if e.response.content:
            try:
                error_data = e.response.json()
                error_msg += f": {error_data.get('error', {}).get('message', str(error_data))}"
            except:
                error_msg += f": {e.response.text}"
        return f"火山引擎API调用出错: {error_msg}"
    except Exception as e:
        print(f"火山引擎API调用失败: {e}")
        print(f"错误类型: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return f"火山引擎API调用出错: {str(e)}"

# dify API调用功能
def call_dify_api(messages):
    """调用dify API，支持文字和图片输入"""
    try:
        if not DIFY_API_KEY:
            return "错误：未配置dify API密钥"
        
        # 构建完整URL
        url = f"{DIFY_API_BASE}{DIFY_CHAT_ENDPOINT}"
        
        # 设置请求头
        headers = {
            "Authorization": f"Bearer {DIFY_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # 处理messages，提取query
        # 假设最后一条消息是用户的问题
        user_query = ""
        for msg in messages:
            if msg["role"] == "user":
                user_query = msg["content"]
        
        if not user_query:
            return "错误：未提取到用户问题"
        
        # 处理图片（如果有）
        files = []
        # 检查是否有图片URL
        for msg in messages:
            if isinstance(msg["content"], list):
                for content_part in msg["content"]:
                    if content_part["type"] == "image_url":
                        image_url = content_part["image_url"]["url"]
                        files.append({
                            "type": "image",
                            "transfer_method": "remote_url",
                            "url": image_url
                        })
        
        # 构建请求体
        payload = {
            "inputs": {},
            "query": user_query,
            "response_mode": "streaming",  # 使用streaming响应模式
            "conversation_id": "",
            "user": "abc-123",
            "files": files
        }
        
        print(f"调用dify API: {url}")
        print(f"用户问题: {user_query[:100]}...")
        print(f"图片数量: {len(files)}")
        print(f"请求头: {headers}")
        print(f"请求体: {json.dumps(payload, ensure_ascii=False)[:500]}...")
        
        # 增加超时时间到120秒，并添加重试机制
        import time
        max_retries = 2
        retry_delay = 5
        
        response = None
        full_answer = ""
        
        for attempt in range(max_retries + 1):
            try:
                # 发送流式请求
                response = requests.post(url, headers=headers, json=payload, timeout=120, stream=True)
                response.raise_for_status()
                print(f"第 {attempt + 1} 次请求成功")
                
                # 处理流式响应
                events = []
                for line in response.iter_lines():
                    if line:
                        line = line.decode('utf-8')
                        print(f"响应行: {line}")
                        
                        # 检查是否是data行
                        if line.startswith('data: '):
                            data = line[6:].strip()
                            try:
                                event_data = json.loads(data)
                                events.append(event_data)
                                
                                # 提取消息内容
                                if event_data['event'] == 'message':
                                    answer_part = event_data.get('answer', '')
                                    if answer_part:
                                        full_answer += answer_part
                                # 检查是否是消息结束事件
                                elif event_data['event'] == 'message_end':
                                    break
                            except json.JSONDecodeError as e:
                                print(f"解析JSON失败: {e}")
                
                # 如果成功获取到回答，跳出循环
                if full_answer:
                    break
                    
            except requests.exceptions.ReadTimeout as e:
                if attempt < max_retries:
                    print(f"第 {attempt + 1} 次请求超时，{retry_delay} 秒后重试...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    print(f"所有重试均失败，请求超时")
                    raise e
            except requests.exceptions.RequestException as e:
                print(f"第 {attempt + 1} 次请求失败: {e}")
                if attempt < max_retries:
                    print(f"{retry_delay} 秒后重试...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    raise e
        
        # 如果没有获取到完整回答，尝试从响应中提取
        if not full_answer and response:
            try:
                # 尝试将整个响应作为JSON解析
                response_content = response.content.decode('utf-8')
                if response_content.strip() and not response_content.startswith('data: '):
                    result = json.loads(response_content)
                    print(f"dify API响应: {json.dumps(result, ensure_ascii=False)[:500]}...")
                    
                    # 根据dify API响应格式提取结果
                    if result.get("answer"):
                        full_answer = result["answer"]
                    elif result.get("choices") and len(result["choices"]) > 0:
                        full_answer = result["choices"][0].get("message", {}).get("content", "")
                    elif result.get("message"):
                        full_answer = result["message"]
            except json.JSONDecodeError as e:
                print(f"解析JSON失败: {e}")
        
        if full_answer:
            print(f"dify API响应: {full_answer[:500]}...")
            return full_answer
        else:
            return f"API返回结果格式不正确: 未获取到有效回答"
            
    except requests.exceptions.ReadTimeout:
        return f"dify API调用出错: 请求超时（已重试{max_retries}次）"
    except requests.exceptions.ConnectionError:
        return f"dify API调用出错: 连接失败，请检查网络连接"
    except requests.exceptions.HTTPError as e:
        error_msg = f"HTTP错误: {e.response.status_code}"
        if e.response.content:
            try:
                error_data = e.response.json()
                error_msg += f": {error_data.get('error', {}).get('message', str(error_data))}"
            except:
                error_msg += f": {e.response.text}"
        return f"dify API调用出错: {error_msg}"
    except Exception as e:
        print(f"dify API调用失败: {e}")
        print(f"错误类型: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return f"dify API调用出错: {str(e)}"

# 本地模型调用功能
def call_local_model(messages):
    """调用本地模型，接口为http://127.0.0.1:1234"""
    try:
        url = "http://127.0.0.1:1234/v1/chat/completions"
        headers = {
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "google/gemma-3-4b",  # 使用示例中的模型名称格式
            "stream": False,
            "messages": messages,
            "max_tokens": -1,  # 使用-1表示无限制
            "temperature": 0.7
        }
        
        print(f"调用本地模型API: {url}")
        print(f"消息数量: {len(messages)}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        print(f"本地模型API响应: {json.dumps(result, ensure_ascii=False)[:200]}...")
        
        # 处理响应
        if result.get('choices') and len(result['choices']) > 0:
            return result['choices'][0]['message']['content']
        else:
            return f"本地模型API返回结果格式不正确: {json.dumps(result, ensure_ascii=False)}"
            
    except Exception as e:
        print(f"本地模型API调用失败: {e}")
        print(f"错误类型: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return f"本地模型API调用出错: {str(e)}"

@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """处理图片上传和问题输入，调用硅基流动或火山引擎API进行分析"""
    try:
        # 获取请求参数
        mode = request.form.get('mode', 'text')
        question = request.form.get('question')
        ai_background = request.form.get('ai_background', '')
        ai_model = request.form.get('ai_model', 'siliconflow')
        
        print(f"接收到请求：")
        print(f"  mode: {mode}")
        print(f"  question: {question[:100]}...")
        print(f"  ai_background: {ai_background[:100]}...")
        print(f"  ai_model: {ai_model}")
        
        # 检查请求中是否包含问题
        if not question:
            return jsonify({'error': '未提供问题'}), 400
        
        # 设置默认AI背景
        default_background = "你是一名AIT系统工程师，擅长解决各种技术问题。"
        system_prompt = ai_background if ai_background else default_background
        
        # 检查是否需要调用RAG数据
        use_rag = request.form.get('use_rag', 'false').lower() == 'true'
        rag_result = ""
        if use_rag:
            print("启用RAG数据调用")
            # 1. 先调用RAG数据
            try:
                from rag_service import rag_service
                # 使用用户问题作为查询
                rag_result = rag_service.get_rag_context(question, k=3)
                if rag_result:
                    # 2. 合并RAG数据到system提示
                    print(f"RAG上下文长度: {len(rag_result)} 字符")
                    # 更新系统提示，添加RAG上下文
                    system_prompt = f"{system_prompt}\n\n基于以下相关文档内容回答问题：\n\n{rag_result}"
            except ImportError as rag_error:
                print(f"RAG功能未安装或已禁用: {rag_error}")
                # 继续执行，不影响正常流程
            except Exception as rag_error:
                print(f"RAG调用失败: {rag_error}")
                # 继续执行，不影响正常流程
        else:
            print("未启用RAG数据调用")
        
        print(f"最终使用的系统提示：{system_prompt[:100]}...")
        
        # 构建用户内容
        user_content = question
        if mode == 'image':
            # 图片模式处理
            # 检查请求中是否包含图片
            if 'images' not in request.files:
                return jsonify({'error': '未提供图片'}), 400
            
            # 获取所有图片文件
            image_files = request.files.getlist('images')
            
            # 验证图片数量（最多9张）
            if len(image_files) == 0:
                return jsonify({'error': '未提供图片'}), 400
            
            # 构建图片用户内容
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
        
        # 3. 合并system和user信息，构建最终消息列表
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_content
            }
        ]
        
        print(f"消息列表构建完成，包含 {len(messages)} 条消息")
    
    # 根据用户选择的模型调用不同的API
        if ai_model == 'ark':
            # 调用火山引擎-文生文API
            print("使用火山引擎-文生文API进行分析")
            # 设置火山引擎模型名称
            model_name = ARK_MODEL_NAME
            # 火山引擎-文生文API只支持文字模式
            if mode == 'text':
                result = call_ark_api(messages)
            else:
                # 图片模式下，建议切换到火山引擎-图生文或其他模型
                result = "火山引擎-文生文API不支持图片模式，建议切换到火山引擎-图生文或硅基流动模型"
        elif ai_model == 'ark_vision':
            # 调用火山引擎-图生文API
            print("使用火山引擎-图生文API进行分析")
            # 设置火山引擎图生文模型名称
            model_name = ARK_MODEL_NAME_VISION
            # 调用火山引擎API，支持文字和图片模式
            result = call_ark_api(messages, model=model_name)
        elif ai_model == 'local':
            # 调用本地模型API
            print("使用本地模型API进行分析")
            # 设置本地模型名称
            model_name = "local-model"
            # 调用本地模型API
            if mode == 'text':
                result = call_local_model(messages)
            else:
                # 本地模型可能不支持图片模式，返回提示信息
                result = "本地模型API当前不支持图片模式，建议切换到文字模式"
        elif ai_model == 'dify':
            # 调用dify API
            print("使用dify API进行分析")
            # 调用dify API，支持文字和图片模式
            result = call_dify_api(messages)
        else:
            # 默认调用硅基流动API
            print("使用硅基流动API进行分析")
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
        
        return jsonify({'result': result, 'log_status': log_status, 'rag_result': rag_result if use_rag else ""})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rag-query', methods=['POST'])
def rag_query():
    """RAG查询端点 - 已禁用"""
    try:
        return jsonify({'error': 'RAG功能暂时禁用'}), 503
    except Exception as e:
        print(f"RAG查询失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/rag-collections', methods=['GET'])
def rag_collections():
    """获取所有向量存储集合 - 已禁用"""
    try:
        return jsonify({'error': 'RAG功能暂时禁用'}), 503
    except Exception as e:
        print(f"获取向量存储集合失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)