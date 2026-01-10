import json
import os

# 日志文件路径
log_file = 'logs/logs.json'

try:
    # 检查文件是否存在
    if not os.path.exists(log_file):
        print("日志文件不存在")
        exit(1)
    
    # 读取日志文件
    with open(log_file, 'r', encoding='utf-8') as f:
        logs = json.load(f)
    
    # 检查日志格式
    if not isinstance(logs, list):
        print(f"日志文件格式错误，预期是列表，实际是: {type(logs).__name__}")
        exit(1)
    
    print(f"日志文件包含 {len(logs)} 条记录")
    
    if logs:
        # 打印第一条日志的字段
        print("日志字段:")
        for field in logs[0].keys():
            print(f"  - {field}")
        
        # 打印前3条日志的system字段
        print("\n前3条日志的system字段:")
        for i, log in enumerate(logs[:3]):
            system = log.get('system', '无')
            print(f"  {i+1}. {system[:100]}...")
    
    print("\n日志文件检查完成，格式正确")
    
except json.JSONDecodeError as e:
    print(f"JSON解析错误: {e}")
    print(f"错误位置: 行 {e.lineno}, 列 {e.colno}")
except Exception as e:
    print(f"其他错误: {e}")
    import traceback
    traceback.print_exc()