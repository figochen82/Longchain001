#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试向量存储，检查其中的文档数量
"""

import os
from langchain_chroma import Chroma
from real_embedding_model import RealEmbeddingModel

# 设置向量存储目录
VECTOR_STORE_DIR = "./vector_stores"
collection_name = "default"

# 初始化嵌入模型
embedding_model = RealEmbeddingModel()

# 尝试从磁盘加载向量存储
vector_store_path = os.path.join(VECTOR_STORE_DIR, collection_name)
if os.path.exists(vector_store_path):
    print(f"从磁盘加载向量存储实例，集合名: {collection_name}")
    vector_store = Chroma(
        collection_name=collection_name,
        persist_directory=vector_store_path,
        embedding_function=embedding_model
    )
    
    # 获取集合中的文档数量
    try:
        # 使用get方法获取集合
        collection = vector_store._client.get_collection(collection_name)
        
        # 获取集合中的文档数量
        count = collection.count()
        print(f"向量存储 {collection_name} 中的文档数量: {count}")
        
        # 尝试执行一次简单的相似性搜索
        query = "测试查询"
        results = vector_store.similarity_search(query, k=2)
        print(f"相似性搜索结果数量: {len(results)}")
        
        # 打印结果内容
        for i, result in enumerate(results):
            print(f"\n结果 {i+1}:")
            print(f"内容: {result.page_content[:100]}...")
            print(f"元数据: {result.metadata}")
            
    except Exception as e:
        print(f"获取文档数量失败: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"向量存储 {collection_name} 不存在")
