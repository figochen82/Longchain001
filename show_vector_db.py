#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
显示向量数据库内容的脚本
"""

import os
from langchain_chroma import Chroma
from mock_rag_demo import MockEmbeddingModel

# 设置向量存储目录
VECTOR_STORE_DIR = "./vector_stores"
COLLECTION_NAME = "default"

def show_vector_db_content(max_docs=5):
    """显示向量数据库内容"""
    print("=== 向量数据库内容 ===")
    print(f"向量存储目录: {VECTOR_STORE_DIR}")
    print(f"集合名称: {COLLECTION_NAME}")
    print()
    
    try:
        # 初始化嵌入模型
        embedding_model = MockEmbeddingModel()
        
        # 连接到向量存储
        print("正在连接向量存储...")
        vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=os.path.join(VECTOR_STORE_DIR, COLLECTION_NAME),
            embedding_function=embedding_model
        )
        print("向量存储连接成功！")
        print()
        
        # 获取集合中的所有文档
        print("正在获取所有文档...")
        all_docs = vector_store.get()
        total_docs = len(all_docs['documents'])
        print(f"共找到 {total_docs} 个文档块，将显示前 {max_docs} 个文档块")
        print()
        
        # 显示前max_docs个文档的内容和元数据
        for i, (doc_content, doc_metadata) in enumerate(zip(all_docs['documents'][:max_docs], all_docs['metadatas'][:max_docs])):
            print(f"=== 文档块 {i+1} ===")
            print(f"内容: {doc_content[:200]}...")  # 只显示前200个字符
            print(f"元数据:")
            for key, value in doc_metadata.items():
                print(f"  - {key}: {value}")
            print(f"文档ID: {all_docs['ids'][i]}")
            print()
        
        # 显示剩余文档数量
        if total_docs > max_docs:
            print(f"... 还有 {total_docs - max_docs} 个文档块未显示 ...")
        
        print("=== 向量数据库内容显示完成 ===")
        
    except Exception as e:
        print(f"错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    show_vector_db_content()