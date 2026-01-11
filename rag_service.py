#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务模块
用于处理文件嵌入和基于RAG的查询
"""

import os
import json
from typing import List, Dict, Any
from langchain_community.document_loaders import TextLoader, PyPDFLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

# 导入模拟嵌入模型或真实嵌入模型
from mock_rag_demo import MockEmbeddingModel

# 设置向量存储目录
VECTOR_STORE_DIR = "./vector_stores"
os.makedirs(VECTOR_STORE_DIR, exist_ok=True)

class RAGService:
    """RAG服务类，用于处理文件嵌入和查询"""
    
    def __init__(self):
        # 初始化嵌入模型（使用模拟模型或真实模型）
        self.embedding_model = MockEmbeddingModel()
        # 向量存储实例字典，键为collection_name
        self.vector_stores = {}
    
    def load_document(self, file_path: str) -> List[Any]:
        """加载文档"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.txt':
            loader = TextLoader(file_path, encoding="utf-8")
        elif file_extension == '.pdf':
            loader = PyPDFLoader(file_path)
        elif file_extension == '.md':
            loader = UnstructuredMarkdownLoader(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_extension}")
        
        return loader.load()
    
    def split_documents(self, documents: List[Any]) -> List[Any]:
        """文档分块"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=50,
            length_function=len,
            add_start_index=True,
        )
        return text_splitter.split_documents(documents)
    
    def create_vector_store(self, documents: List[Any], collection_name: str = "default") -> Chroma:
        """创建向量存储"""
        # 分块文档
        splits = self.split_documents(documents)
        
        # 创建向量存储
        vector_store = Chroma.from_documents(
            documents=splits,
            embedding=self.embedding_model,
            persist_directory=os.path.join(VECTOR_STORE_DIR, collection_name),
            collection_name=collection_name
        )
        
        # 保存到向量存储字典
        self.vector_stores[collection_name] = vector_store
        
        return vector_store
    
    def add_document_to_vector_store(self, file_path: str, collection_name: str = "default") -> Dict[str, Any]:
        """将单个文档添加到向量存储"""
        try:
            # 加载文档
            documents = self.load_document(file_path)
            
            # 获取或创建向量存储
            if collection_name in self.vector_stores:
                vector_store = self.vector_stores[collection_name]
            else:
                vector_store = self.create_vector_store([], collection_name)
            
            # 分块文档
            splits = self.split_documents(documents)
            
            # 添加到向量存储
            vector_store.add_documents(splits)
            
            # 持久化向量存储
            vector_store.persist()
            
            return {
                "success": True,
                "message": f"文件已成功添加到向量存储 {collection_name}",
                "document_count": len(splits),
                "collection_name": collection_name
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"添加文件到向量存储失败: {str(e)}"
            }
    
    def get_vector_store(self, collection_name: str = "default") -> Chroma:
        """获取向量存储实例"""
        if collection_name in self.vector_stores:
            return self.vector_stores[collection_name]
        
        # 尝试从磁盘加载
        vector_store_path = os.path.join(VECTOR_STORE_DIR, collection_name)
        if os.path.exists(vector_store_path):
            vector_store = Chroma(
                collection_name=collection_name,
                persist_directory=vector_store_path,
                embedding_function=self.embedding_model
            )
            self.vector_stores[collection_name] = vector_store
            return vector_store
        
        # 创建新的向量存储
        return self.create_vector_store([], collection_name)
    
    def similarity_search(self, query: str, collection_name: str = "default", k: int = 4) -> List[Any]:
        """相似性搜索"""
        vector_store = self.get_vector_store(collection_name)
        return vector_store.similarity_search(query, k=k)
    
    def get_rag_context(self, query: str, collection_name: str = "default", k: int = 4) -> str:
        """获取RAG上下文"""
        results = self.similarity_search(query, collection_name, k=k)
        context = "\n\n".join([result.page_content for result in results])
        return context
    
    def list_collections(self) -> List[str]:
        """列出所有向量存储集合"""
        collections = []
        if os.path.exists(VECTOR_STORE_DIR):
            for item in os.listdir(VECTOR_STORE_DIR):
                item_path = os.path.join(VECTOR_STORE_DIR, item)
                if os.path.isdir(item_path):
                    collections.append(item)
        return collections
    
    def delete_collection(self, collection_name: str) -> bool:
        """删除向量存储集合"""
        if collection_name in self.vector_stores:
            del self.vector_stores[collection_name]
        
        # 删除磁盘上的文件
        import shutil
        collection_path = os.path.join(VECTOR_STORE_DIR, collection_name)
        if os.path.exists(collection_path):
            shutil.rmtree(collection_path)
            return True
        return False

# 创建全局RAG服务实例
rag_service = RAGService()
