#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CPU-only RAG系统演示脚本
演示完整的RAG流程：文档处理 -> 嵌入生成 -> 向量存储 -> 检索生成
"""

import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_community.llms import LlamaCpp
from langchain_core.callbacks.manager import CallbackManager
from langchain_core.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

# 设置临时目录
TEMP_DIR = "./temp_rag_demo"
os.makedirs(TEMP_DIR, exist_ok=True)


def create_sample_documents():
    """创建示例文档用于演示"""
    print("=== 创建示例文档 ===")
    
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
    
    return [os.path.join(TEMP_DIR, doc["filename"]) for doc in documents]


def setup_embedding_model():
    """设置嵌入模型"""
    print("\n=== 设置嵌入模型 ===")
    
    # 使用轻量级的all-MiniLM-L6-v2模型，适合CPU运行
    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},  # 明确指定CPU
        encode_kwargs={'normalize_embeddings': True, 'batch_size': 32}  # 优化批量处理
    )
    
    print("嵌入模型: sentence-transformers/all-MiniLM-L6-v2")
    return embedding_model


def setup_vector_store(doc_files, embedding_model):
    """设置向量数据库"""
    print("\n=== 设置向量数据库 ===")
    
    # 加载文档
    documents = []
    for file_path in doc_files:
        loader = TextLoader(file_path, encoding="utf-8")
        documents.extend(loader.load())
    
    # 文档分块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        length_function=len,
        add_start_index=True,
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"文档分块: {len(splits)} 块")
    
    # 创建向量存储
    vector_store = Chroma.from_documents(
        documents=splits,
        embedding=embedding_model,
        persist_directory=os.path.join(TEMP_DIR, "chroma_db"),
        collection_name="demo_docs"
    )
    
    print("向量数据库: Chroma (内存模式)")
    return vector_store


def setup_llm():
    """设置量化的大语言模型"""
    print("\n=== 设置生成模型 ===")
    print("注意：这是演示，实际使用需要下载量化模型文件")
    print("推荐模型：Mistral-7B-Instruct-v0.2 (4-bit量化)")
    print("下载地址：https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF")
    
    # 这里我们使用一个占位符，实际使用时需要替换为真实的模型路径
    model_path = "path/to/your/quantized/model.gguf"
    
    # 配置回调管理器
    callback_manager = CallbackManager([StreamingStdOutCallbackHandler()])
    
    try:
        # 尝试初始化LLM（仅用于演示，实际运行需要真实模型）
        llm = LlamaCpp(
            model_path=model_path,
            n_ctx=2048,
            n_threads=os.cpu_count(),  # 使用所有CPU核心
            n_gpu_layers=0,  # 0表示纯CPU运行
            f16_kv=True,
            callback_manager=callback_manager,
            verbose=True,
        )
        print(f"生成模型: {model_path}")
        return llm
    except Exception as e:
        print(f"模型未找到，使用模拟LLM: {e}")
        return None


def create_rag_chain(vector_store, llm):
    """创建RAG检索链"""
    print("\n=== 创建RAG检索链 ===")
    
    if llm is None:
        # 使用模拟的RAG链（用于演示）
        print("使用模拟RAG链")
        
        class MockRAGChain:
            def __call__(self, inputs):
                query = inputs["query"]
                print(f"\n=== 模拟RAG回答 ===")
                print(f"查询: {query}")
                print(f"模拟回答: 这是一个关于'{query}'的示例回答。在实际部署中，这里会显示来自量化模型的真实回答。")
                return {
                    "result": f"这是一个关于'{query}'的示例回答。在实际部署中，这里会显示来自量化模型的真实回答。",
                    "source_documents": []
                }
        
        return MockRAGChain()
    
    # 创建真实的RAG链
    rag_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",  # CPU友好的链类型
        retriever=vector_store.as_retriever(search_kwargs={"k": 3}),
        return_source_documents=True
    )
    
    print("RAG链创建成功")
    return rag_chain


def test_rag_system(rag_chain):
    """测试RAG系统"""
    print("\n=== 测试RAG系统 ===")
    
    test_queries = [
        "什么是RAG技术？",
        "模型量化有哪些方法？",
        "CPU部署AI模型的挑战是什么？"
    ]
    
    for query in test_queries:
        print(f"\n--- 查询: {query} ---")
        result = rag_chain({"query": query})
        print(f"\n回答: {result['result']}")
        if result.get("source_documents"):
            print(f"\n来源文档: {len(result['source_documents'])}")
            for i, doc in enumerate(result["source_documents"]):
                print(f"  {i+1}. {doc.metadata['source']}: {doc.page_content[:100]}...")


def main():
    """主函数"""
    print("="*60)
    print("CPU-only RAG系统演示")
    print("="*60)
    
    try:
        # 1. 创建示例文档
        doc_files = create_sample_documents()
        
        # 2. 设置嵌入模型
        embedding_model = setup_embedding_model()
        
        # 3. 设置向量数据库
        vector_store = setup_vector_store(doc_files, embedding_model)
        
        # 4. 设置生成模型
        llm = setup_llm()
        
        # 5. 创建RAG链
        rag_chain = create_rag_chain(vector_store, llm)
        
        # 6. 测试RAG系统
        test_rag_system(rag_chain)
        
        print("\n" + "="*60)
        print("RAG系统演示完成")
        print("实际部署步骤：")
        print("1. 下载量化模型（如Mistral-7B-Instruct-v0.2-GGUF）")
        print("2. 修改model_path为实际模型路径")
        print("3. 添加更多实际文档到系统")
        print("4. 调整RAG参数优化性能")
        print("="*60)
        
    except Exception as e:
        print(f"演示出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理临时文件（可选）
        # import shutil
        # shutil.rmtree(TEMP_DIR)
        pass


if __name__ == "__main__":
    main()
