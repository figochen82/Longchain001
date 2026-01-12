#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试真实嵌入模型
"""

from real_embedding_model import RealEmbeddingModel
from rag_service import rag_service

def test_real_embedding():
    """测试真实嵌入模型"""
    print("=== 测试真实嵌入模型 ===")
    
    # 测试1: 初始化真实嵌入模型
    print("\n1. 测试初始化真实嵌入模型:")
    embedding_model = RealEmbeddingModel()
    print(f"   模型维度: {embedding_model.dimensions}")
    
    # 测试2: 文档嵌入生成
    print("\n2. 测试文档嵌入生成:")
    test_docs = [
        "这是关于RAG技术的文档",
        "这是关于微积分的文档",
        "这是关于旅游的文档"
    ]
    embeddings = embedding_model.embed_documents(test_docs)
    for i, (doc, embedding) in enumerate(zip(test_docs, embeddings)):
        print(f"   文档 {i+1}: {doc}")
        print(f"   嵌入向量长度: {len(embedding)}")
        print(f"   向量前5个值: {embedding[:5]}")
    
    # 测试3: 查询嵌入生成
    print("\n3. 测试查询嵌入生成:")
    test_query = "什么是RAG技术？"
    query_embedding = embedding_model.embed_query(test_query)
    print(f"   查询: {test_query}")
    print(f"   查询嵌入向量长度: {len(query_embedding)}")
    print(f"   向量前5个值: {query_embedding[:5]}")
    
    # 测试4: 测试RAG服务的嵌入功能
    print("\n4. 测试RAG服务的嵌入功能:")
    print(f"   RAG服务嵌入模型: {type(rag_service.embedding_model).__name__}")
    
    # 测试5: 测试相似性搜索
    print("\n5. 测试相似性搜索:")
    results = rag_service.similarity_search("什么是RAG技术？", k=3)
    print(f"   搜索到 {len(results)} 个结果")
    for i, result in enumerate(results):
        print(f"   结果 {i+1}:")
        print(f"   内容: {result.page_content[:100]}...")
        print(f"   来源: {result.metadata.get('source', '未知')}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_real_embedding()