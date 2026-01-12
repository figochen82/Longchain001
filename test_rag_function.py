#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试RAG功能，包括文档添加和相似性搜索
"""

import os

# 添加当前目录到Python路径
import sys
sys.path.append('.')

# 导入RAG服务
from rag_service import rag_service

def test_rag_function():
    """测试RAG功能"""
    print("开始测试RAG功能")
    
    # 1. 准备测试文档
    test_file_path = "./test_rag.txt"
    if not os.path.exists(test_file_path):
        print(f"测试文件不存在: {test_file_path}")
        return
    
    print(f"测试文件: {test_file_path}")
    
    # 2. 删除旧的向量存储（如果存在）
    print("\n1. 删除旧的向量存储（如果存在）")
    rag_service.delete_collection("default")
    print("旧的向量存储已删除")
    
    # 3. 将测试文档添加到向量存储
    print("\n2. 将测试文档添加到向量存储")
    result = rag_service.add_document_to_vector_store(test_file_path)
    print(f"添加结果: {result}")
    
    if not result["success"]:
        print("文档添加失败，测试结束")
        return
    
    # 4. 执行RAG查询
    print("\n3. 执行RAG查询")
    
    # 测试查询列表
    test_queries = [
        "RAG的工作原理是什么？",
        "RAG系统的关键组件有哪些？",
        "RAG技术的应用场景包括哪些？",
        "如何评估RAG系统的性能？",
        "RAG技术的发展趋势是什么？"
    ]
    
    for query in test_queries:
        print(f"\n查询: {query}")
        
        # 执行相似性搜索
        results = rag_service.similarity_search(query, k=3)
        print(f"相似性搜索结果数量: {len(results)}")
        
        if results:
            # 打印结果
            for i, result in enumerate(results):
                print(f"\n结果 {i+1}:")
                print(f"内容: {result.page_content[:150]}...")
                print(f"元数据: {result.metadata}")
        else:
            print("没有找到相关结果")
        
        # 获取RAG上下文
        rag_context = rag_service.get_rag_context(query, k=3)
        print(f"\nRAG上下文长度: {len(rag_context)} 字符")
        print(f"RAG上下文前200字符: {rag_context[:200]}...")
    
    print("\nRAG功能测试完成")

if __name__ == "__main__":
    test_rag_function()
