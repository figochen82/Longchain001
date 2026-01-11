#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版CPU-only RAG系统演示
聚焦核心组件：文档加载 -> 文本分块 -> 嵌入生成 -> 向量存储
"""

import os

# 设置临时目录
TEMP_DIR = "./simple_rag_demo"
os.makedirs(TEMP_DIR, exist_ok=True)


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
    
    return [os.path.join(TEMP_DIR, doc["filename"]) for doc in documents]


def load_documents(doc_files):
    """加载文档"""
    print("\n=== 2. 加载文档 ===")
    
    from langchain_community.document_loaders import TextLoader
    
    documents = []
    for file_path in doc_files:
        loader = TextLoader(file_path, encoding="utf-8")
        docs = loader.load()
        documents.extend(docs)
        print(f"加载文档: {file_path} (共{len(docs)}个文档)")
    
    print(f"总计加载: {len(documents)}个文档")
    return documents


def split_documents(documents):
    """文档分块"""
    print("\n=== 3. 文档分块 ===")
    
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50,
        length_function=len,
        add_start_index=True,
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"文档分块: {len(splits)}块")
    
    # 显示前2个分块示例
    for i, split in enumerate(splits[:2]):
        print(f"\n分块示例{i+1}:")
        print(f"来源: {split.metadata['source']}")
        print(f"内容: {split.page_content[:100]}...")
    
    return splits


def create_embeddings(splits):
    """生成嵌入"""
    print("\n=== 4. 生成文本嵌入 ===")
    
    from langchain_community.embeddings import HuggingFaceEmbeddings
    
    # 使用轻量级的all-MiniLM-L6-v2模型，适合CPU运行
    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},  # 明确指定CPU
        encode_kwargs={'normalize_embeddings': True, 'batch_size': 32}  # 优化批量处理
    )
    
    print(f"使用嵌入模型: sentence-transformers/all-MiniLM-L6-v2")
    print(f"生成嵌入...")
    
    # 为前3个分块生成嵌入（演示用，实际会为所有分块生成）
    sample_texts = [split.page_content for split in splits[:3]]
    sample_embeddings = embedding_model.embed_documents(sample_texts)
    
    print(f"嵌入生成完成")
    print(f"每个嵌入向量维度: {len(sample_embeddings[0])}")
    print(f"前3个分块嵌入示例: 已生成")
    
    return embedding_model


def setup_vector_store(splits, embedding_model):
    """设置向量数据库"""
    print("\n=== 5. 设置向量数据库 ===")
    
    from langchain_community.vectorstores import Chroma
    
    # 创建向量存储
    vector_store = Chroma.from_documents(
        documents=splits,
        embedding=embedding_model,
        persist_directory=os.path.join(TEMP_DIR, "chroma_db"),
        collection_name="demo_docs"
    )
    
    print(f"向量数据库创建完成")
    print(f"向量数量: {vector_store._collection.count()}")
    
    # 测试检索
    test_query = "什么是RAG技术？"
    print(f"\n测试检索：'{test_query}'")
    
    results = vector_store.similarity_search(test_query, k=2)
    for i, result in enumerate(results):
        print(f"\n检索结果{i+1}:")
        print(f"来源: {result.metadata['source']}")
        print(f"内容: {result.page_content[:150]}...")
    
    return vector_store


def main():
    """主函数"""
    print("="*60)
    print("简化版CPU-only RAG系统演示")
    print("="*60)
    
    try:
        # 1. 创建示例文档
        doc_files = create_sample_documents()
        
        # 2. 加载文档
        documents = load_documents(doc_files)
        
        # 3. 文档分块
        splits = split_documents(documents)
        
        # 4. 生成嵌入
        embedding_model = create_embeddings(splits)
        
        # 5. 设置向量数据库
        vector_store = setup_vector_store(splits, embedding_model)
        
        print("\n" + "="*60)
        print("演示完成！")
        print("\n核心组件已成功部署：")
        print("✓ 文档加载器（TextLoader）")
        print("✓ 文本分块器（RecursiveCharacterTextSplitter）")
        print("✓ 嵌入模型（all-MiniLM-L6-v2，CPU优化）")
        print("✓ 向量数据库（Chroma，内存模式）")
        
        print("\n后续步骤：")
        print("1. 下载量化模型：https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF")
        print("2. 安装llama-cpp-python：pip install llama-cpp-python")
        print("3. 集成生成模型，构建完整RAG链")
        print("4. 部署为API服务：使用FastAPI + Uvicorn")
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
