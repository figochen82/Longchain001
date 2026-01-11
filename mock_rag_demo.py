#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用模拟模型的RAG系统演示脚本
无需实际下载模型文件，适合网络受限环境
"""

import os
from typing import List, Dict, Any

# 设置临时目录
TEMP_DIR = "./mock_rag_demo"
os.makedirs(TEMP_DIR, exist_ok=True)


class MockEmbeddingModel:
    """模拟嵌入模型"""
    def __init__(self):
        self.dimensions = 384  # 模拟all-MiniLM-L6-v2的维度
        print(f"✅ 初始化模拟嵌入模型 (维度: {self.dimensions})")
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """模拟文档嵌入生成"""
        # 生成随机嵌入向量（实际应用中使用真实模型）
        import random
        return [[random.random() for _ in range(self.dimensions)] for _ in texts]
    
    def embed_query(self, text: str) -> List[float]:
        """模拟查询嵌入生成"""
        import random
        return [random.random() for _ in range(self.dimensions)]


class MockVectorStore:
    """模拟向量数据库"""
    def __init__(self, documents: List[Any], embedding: Any):
        self.documents = documents
        self.embedding = embedding
        self.collection_name = "demo_docs"
        print(f"✅ 创建模拟向量存储 (文档数: {len(documents)})")
    
    def similarity_search(self, query: str, k: int = 4) -> List[Any]:
        """模拟相似性搜索"""
        # 随机返回k个文档（实际应用中使用真实向量搜索）
        import random
        return random.sample(self.documents, min(k, len(self.documents)))
    
    def as_retriever(self, search_kwargs: Dict[str, Any] = None):
        """返回模拟检索器"""
        class MockRetriever:
            def __init__(self, vector_store, k):
                self.vector_store = vector_store
                self.k = k
            
            def get_relevant_documents(self, query: str) -> List[Any]:
                return self.vector_store.similarity_search(query, self.k)
        
        k = search_kwargs.get("k", 4) if search_kwargs else 4
        return MockRetriever(self, k)


class MockLLM:
    """模拟大语言模型"""
    def __init__(self):
        self.model_name = "mock-llm"
        print(f"✅ 初始化模拟生成模型")
    
    def __call__(self, prompt: str, stop: List[str] = None) -> str:
        """模拟模型生成"""
        return f"这是对查询 '{prompt}' 的模拟回答。在实际应用中，这里会显示来自真实量化模型的回答。"


class MockRAGChain:
    """模拟RAG检索链"""
    def __init__(self, retriever: Any, llm: Any):
        self.retriever = retriever
        self.llm = llm
        print(f"✅ 创建模拟RAG链")
    
    def __call__(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """模拟RAG链调用"""
        query = inputs["query"]
        
        # 模拟检索相关文档
        relevant_docs = self.retriever.get_relevant_documents(query)
        
        # 模拟生成回答
        prompt = f"根据以下文档回答问题：\n\n"
        for i, doc in enumerate(relevant_docs):
            prompt += f"文档{i+1}: {doc.page_content[:100]}...\n\n"
        prompt += f"问题: {query}\n回答:"
        
        answer = self.llm(prompt)
        
        return {
            "result": answer,
            "source_documents": relevant_docs
        }


def create_sample_documents():
    """创建示例文档用于演示"""
    print("=== 1. 创建示例文档 ===")
    
    # 创建多个示例文档
    documents = [
        {
            "filename": "doc1.txt",
            "content": "RAG（检索增强生成）是一种结合了信息检索和生成模型的AI技术。它通过从外部知识库检索相关信息，并将这些信息与用户查询一起输入到生成模型中，生成更准确、更具信息量的回答。\n\nRAG系统的主要组件包括：文档处理流水线、嵌入模型、向量数据库和生成模型。"
        },
        {
            "filename": "doc2.txt",
            "content": "模型量化是一种将深度学习模型的权重从高精度（如FP32）转换为低精度（如INT8或INT4）的技术。它可以显著减少模型的内存占用和计算需求，同时保持较高的模型性能。\n\n常见的量化方法包括：\n1. 动态量化：在推理时动态计算量化参数\n2. 静态量化：在量化前使用校准数据集计算量化参数\n3. 量化感知训练：在模型训练过程中考虑量化影响"
        },
        {
            "filename": "doc3.txt",
            "content": "CPU部署AI模型的主要挑战包括：\n1. 计算能力限制：CPU的浮点运算能力远低于GPU\n2. 内存限制：大语言模型占用大量内存\n3. 散热问题：长时间高负载运行可能导致CPU过热\n\n优化策略：\n- 使用轻量级模型\n- 应用模型量化技术\n- 优化代码并行性\n- 使用高效的推理框架"
        }
    ]
    
    # 写入文件
    for doc in documents:
        file_path = os.path.join(TEMP_DIR, doc["filename"])
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(doc["content"])
        print(f"创建文件: {file_path}")
    
    return documents


def load_and_split_documents():
    """加载并分块文档"""
    print("\n=== 2. 加载并分块文档 ===")
    
    from langchain_community.document_loaders import TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    
    # 加载示例文档
    documents = []
    for filename in os.listdir(TEMP_DIR):
        if filename.endswith(".txt"):
            file_path = os.path.join(TEMP_DIR, filename)
            loader = TextLoader(file_path, encoding="utf-8")
            documents.extend(loader.load())
    
    print(f"加载文档: {len(documents)} 个")
    
    # 文档分块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        length_function=len,
        add_start_index=True,
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"文档分块: {len(splits)} 块")
    
    # 显示前2个分块示例
    for i, split in enumerate(splits[:2]):
        print(f"\n分块示例{i+1}:")
        print(f"来源: {split.metadata['source']}")
        print(f"内容: {split.page_content[:100]}...")
    
    return splits


def setup_mock_rag_chain(splits: List[Any]):
    """设置模拟RAG链"""
    print("\n=== 3. 设置模拟RAG组件 ===")
    
    # 1. 创建模拟嵌入模型
    embedding_model = MockEmbeddingModel()
    
    # 2. 创建模拟向量存储
    vector_store = MockVectorStore(documents=splits, embedding=embedding_model)
    
    # 3. 获取检索器
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    
    # 4. 创建模拟生成模型
    llm = MockLLM()
    
    # 5. 创建模拟RAG链
    rag_chain = MockRAGChain(retriever=retriever, llm=llm)
    
    return rag_chain


def test_mock_rag_system(rag_chain: MockRAGChain):
    """测试模拟RAG系统"""
    print("\n=== 4. 测试RAG系统 ===")
    
    test_queries = [
        "什么是RAG技术？",
        "模型量化有哪些方法？",
        "CPU部署AI模型的挑战是什么？"
    ]
    
    for query in test_queries:
        print(f"\n--- 查询: {query} ---")
        result = rag_chain({"query": query})
        print(f"回答: {result['result']}")
        print(f"来源文档: {len(result['source_documents'])} 个")
        for i, doc in enumerate(result["source_documents"]):
            print(f"  {i+1}. {doc.metadata['source']}")


def main():
    """主函数"""
    print("="*60)
    print("使用模拟模型的RAG系统演示")
    print("="*60)
    print("无需实际下载模型文件，适合网络受限环境")
    print("="*60)
    
    try:
        # 1. 创建示例文档
        create_sample_documents()
        
        # 2. 加载并分块文档
        splits = load_and_split_documents()
        
        # 3. 设置模拟RAG链
        rag_chain = setup_mock_rag_chain(splits)
        
        # 4. 测试RAG系统
        test_mock_rag_system(rag_chain)
        
        print("\n" + "="*60)
        print("✅ RAG系统演示完成！")
        print("\n系统组件状态：")
        print("✓ 文档加载器: 正常工作")
        print("✓ 文本分块器: 正常工作")
        print("✓ 嵌入模型: 使用模拟模型")
        print("✓ 向量数据库: 使用模拟存储")
        print("✓ 生成模型: 使用模拟模型")
        print("✓ RAG检索链: 正常工作")
        
        print("\n手动部署步骤：")
        print("1. 下载嵌入模型：")
        print("   模型：sentence-transformers/all-MiniLM-L6-v2")
        print("   下载地址：https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2")
        print("   保存位置：自动保存到HuggingFace缓存目录")
        
        print("\n2. 下载生成模型：")
        print("   模型：Mistral-7B-Instruct-v0.2-GGUF (4-bit量化)")
        print("   下载地址：https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF")
        print("   推荐版本：mistral-7b-instruct-v0.2.Q4_K_M.gguf")
        print("   保存位置：./models/ 目录")
        
        print("\n3. 更新配置：")
        print("   修改 rag_demo.py 中的 model_path 为实际模型路径")
        
        print("\n4. 运行真实RAG演示：")
        print("   python rag_demo.py")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"\n⚠️  演示出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理临时文件（可选）
        # import shutil
        # shutil.rmtree(TEMP_DIR)
        pass


if __name__ == "__main__":
    main()
