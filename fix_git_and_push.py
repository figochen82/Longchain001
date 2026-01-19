import os
import subprocess
import shutil

# 切换到项目目录
os.chdir(r'd:\figo\Obsidian\figo-fovia\Developping\python\Longchain001\Longchain001')

# 尝试删除锁文件
lock_files = [
    '.git/index.lock',
    '.git/refs/heads/WithEmbedding.lock',
    '.git/HEAD.lock'
]

for lock_file in lock_files:
    if os.path.exists(lock_file):
        try:
            os.remove(lock_file)
            print(f'已删除锁文件: {lock_file}')
        except Exception as e:
            print(f'删除锁文件失败 {lock_file}: {e}')

# 重置 git 状态
try:
    subprocess.run(['git', 'reset', '--hard', 'HEAD'], check=True)
    print('已重置 git 状态')
except Exception as e:
    print(f'重置失败: {e}')

# 添加所有更改
try:
    subprocess.run(['git', 'add', 'index.html', 'config.py', 'test_ark_api.py'], check=True)
    print('已添加文件')
except Exception as e:
    print(f'添加文件失败: {e}')

# 提交更改
try:
    subprocess.run([
        'git', 'commit', '-m',
        '添加复制功能和优化前端UI布局\n\n'
        '- 在模型输出结果区域添加复制按钮\n'
        '- 增加 AI 背景设置栏位的深度和间距\n'
        '- 配置火山引擎 API 端点和超时时间\n'
        '- 添加火山引擎 API 测试脚本'
    ], check=True)
    print('已提交更改')
except Exception as e:
    print(f'提交失败: {e}')

# 强制推送
try:
    subprocess.run(['git', 'push', '-f', 'origin', 'WithEmbedding'], check=True)
    print('已强制推送到 GitHub')
except Exception as e:
    print(f'推送失败: {e}')
