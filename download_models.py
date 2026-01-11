#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型下载脚本
用于下载RAG系统所需的模型文件
"""

import os
import requests
from tqdm import tqdm

# 模型保存目录
MODEL_DIR = "./models"
os.makedirs(MODEL_DIR, exist_ok=True)

def download_file(url, save_path):
    """下载文件并显示进度条"""
    print(f"\n下载: {os.path.basename(save_path)}")
    print(f"来源: {url}")
    
    response = requests.get(url, stream=True, allow_redirects=True, verify=False)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    block_size = 8192
    
    with open(save_path, 'wb') as file, tqdm(
        desc=os.path.basename(save_path),
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for data in response.iter_content(block_size):
            bar.update(len(data))
            file.write(data)
    
    print(f"下载完成: {save_path}")
    print(f"文件大小: {os.path.getsize(save_path) / (1024*1024):.2f} MB")

def download_embedding_model():
    """下载嵌入模型（会自动由HuggingFace库处理）"""
    print("=== 下载嵌入模型 ===")
    print("嵌入模型: sentence-transformers/all-MiniLM-L6-v2")
    print("注意: 该模型会在首次使用时自动下载到HuggingFace缓存目录")
    print("您可以运行 simple_rag_demo.py 来触发自动下载")
    
    # 尝试加载模型以触发下载
    try:
        import os
        # 设置环境变量跳过SSL验证
        os.environ['CURL_CA_BUNDLE'] = ''
        os.environ['REQUESTS_CA_BUNDLE'] = ''
        os.environ['HF_HUB_DISABLE_SSL_VALIDATION'] = '1'
        
        from langchain_community.embeddings import HuggingFaceEmbeddings
        from huggingface_hub import HfApi
        
        # 尝试使用HuggingFace Hub API下载模型
        try:
            api = HfApi(verify_ssl=False)
            print("尝试通过HuggingFace Hub API下载模型...")
        except:
            pass
        
        embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("✅ 嵌入模型已成功加载")
        print("嵌入模型下载完成")
        return True
    except Exception as e:
        print(f"⚠️  嵌入模型加载失败: {e}")
        print("请确保您的网络连接正常")
        print("或者您可以手动下载模型文件")
        return False

def download_llm_model():
    """下载量化的大语言模型"""
    print("\n=== 下载生成模型 ===")
    print("模型: Mistral-7B-Instruct-v0.2-GGUF (4-bit量化)")
    print("适合CPU运行的轻量级模型")
    
    # 4-bit量化模型下载地址
    model_url = "https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf"
    model_path = os.path.join(MODEL_DIR, "mistral-7b-instruct-v0.2.Q4_K_M.gguf")
    
    if os.path.exists(model_path):
        print(f"✅ 模型已存在: {model_path}")
        print(f"文件大小: {os.path.getsize(model_path) / (1024*1024):.2f} MB")
        return True
    
    try:
        download_file(model_url, model_path)
        print("✅ 生成模型下载完成")
        return True
    except Exception as e:
        print(f"⚠️  生成模型下载失败: {e}")
        print("您可以尝试手动下载并放置到models目录")
        return False

def main():
    """主函数"""
    print("="*60)
    print("RAG模型下载脚本")
    print("="*60)
    
    # 创建models目录
    os.makedirs(MODEL_DIR, exist_ok=True)
    print(f"模型保存目录: {os.path.abspath(MODEL_DIR)}")
    
    # 下载嵌入模型
    embedding_success = download_embedding_model()
    
    # 下载生成模型
    llm_success = download_llm_model()
    
    print("\n" + "="*60)
    if embedding_success and llm_success:
        print("✅ 所有模型下载完成！")
        print("\n接下来的步骤：")
        print("1. 修改 rag_demo.py 中的 model_path 为：")
        print(f"   model_path = '{os.path.join(MODEL_DIR, 'mistral-7b-instruct-v0.2.Q4_K_M.gguf')}'")
        print("2. 运行 rag_demo.py 测试完整RAG系统")
    else:
        print("⚠️  部分模型下载失败")
        print("请检查错误信息并尝试解决")
    print("="*60)

if __name__ == "__main__":
    main()
