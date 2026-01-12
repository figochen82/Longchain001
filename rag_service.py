#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG服务模块
用于处理文件嵌入和基于RAG的查询
"""

import os
import json
import logging
from typing import List, Dict, Any
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('rag_service.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
from langchain_community.document_loaders import TextLoader, PyPDFLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 导入真实嵌入模型
from real_embedding_model import RealEmbeddingModel

# 从langchain-chroma导入Chroma，替代已弃用的langchain_community.vectorstores.Chroma
from langchain_chroma import Chroma

# 设置向量存储目录
VECTOR_STORE_DIR = "./vector_stores"
os.makedirs(VECTOR_STORE_DIR, exist_ok=True)

class RAGService:
    """RAG服务类，用于处理文件嵌入和查询"""
    
    def __init__(self):
        # 初始化嵌入模型（使用真实模型）
        logger.info("初始化RAG服务")
        self.embedding_model = RealEmbeddingModel()
        # 向量存储实例字典，键为collection_name
        self.vector_stores = {}
        logger.info("RAG服务初始化完成")
    
    def load_document(self, file_path: str) -> List[Any]:
        """加载文档并添加元数据"""
        logger.info(f"开始加载文档: {file_path}")
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension == '.txt':
                logger.info(f"使用TextLoader加载txt文档: {file_path}")
                loader = TextLoader(file_path, encoding="utf-8")
            elif file_extension == '.pdf':
                logger.info(f"使用PyPDFLoader加载pdf文档: {file_path}")
                loader = PyPDFLoader(file_path)
            elif file_extension == '.md':
                logger.info(f"使用UnstructuredMarkdownLoader加载md文档: {file_path}")
                loader = UnstructuredMarkdownLoader(file_path)
            else:
                error_msg = f"不支持的文件类型: {file_extension}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            documents = loader.load()
            
            # 获取文件元数据
            file_stat = os.stat(file_path)
            file_name = os.path.basename(file_path)
            
            # 为每个文档添加丰富的元数据
            for i, doc in enumerate(documents):
                # 基础元数据
                doc.metadata.update({
                    'file_path': file_path,
                    'file_name': file_name,
                    'file_extension': file_extension,
                    'file_size': file_stat.st_size,
                    'creation_time': datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                    'last_modified': datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                    'document_index': i,
                    'total_documents': len(documents),
                    'word_count': len(doc.page_content.split()),
                    'character_count': len(doc.page_content),
                    'content_type': 'text' if file_extension != '.pdf' else 'pdf'
                })
                
                # PDF特定元数据
                if file_extension == '.pdf':
                    # PyPDFLoader已经添加了page_number，这里只需要确保它存在
                    if 'page_number' not in doc.metadata:
                        doc.metadata['page_number'] = i + 1
                # 文本文件元数据
                elif file_extension == '.txt':
                    # 简单文本文件，添加段落信息
                    doc.metadata['paragraph_number'] = i + 1
                # Markdown文件元数据
                elif file_extension == '.md':
                    # 尝试提取Markdown标题作为文档标题
                    lines = doc.page_content.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line.startswith('# '):
                            doc.metadata['title'] = line[2:].strip()
                            break
            
            logger.info(f"文档加载完成: {file_path}, 共 {len(documents)} 个文档块，已添加元数据")
            return documents
        except Exception as e:
            logger.error(f"加载文档失败: {file_path}, 错误: {str(e)}")
            raise
    
    def split_documents(self, documents: List[Any]) -> List[Any]:
        """文档分块"""
        logger.info(f"开始文档分块，原始文档数: {len(documents)}")
        try:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=512,
                chunk_overlap=50,
                length_function=len,
                add_start_index=True,
            )
            splits = text_splitter.split_documents(documents)
            logger.info(f"文档分块完成，生成 {len(splits)} 个文档块")
            return splits
        except Exception as e:
            logger.error(f"文档分块失败: {str(e)}")
            raise
    
    def create_vector_store(self, documents: List[Any], collection_name: str = "default") -> Chroma:
        """创建向量存储"""
        logger.info(f"开始创建向量存储，集合名: {collection_name}")
        try:
            # 分块文档
            splits = self.split_documents(documents)
            
            # 过滤空的文档块
            splits = [split for split in splits if split.page_content.strip()]
            logger.info(f"过滤空文档块后，剩余 {len(splits)} 个有效文档块")
            
            # 检查是否有有效的文档块
            if not splits:
                error_msg = "无法创建空的向量存储，至少需要一个有效的文档块"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            # 创建向量存储
            logger.info(f"正在创建Chroma向量存储，集合名: {collection_name}")
            vector_store = Chroma.from_documents(
                documents=splits,
                embedding=self.embedding_model,
                persist_directory=os.path.join(VECTOR_STORE_DIR, collection_name),
                collection_name=collection_name
            )
            
            # 保存到向量存储字典
            self.vector_stores[collection_name] = vector_store
            logger.info(f"向量存储创建完成，集合名: {collection_name}")
            
            return vector_store
        except Exception as e:
            logger.error(f"创建向量存储失败，集合名: {collection_name}, 错误: {str(e)}")
            raise
    
    def add_document_to_vector_store(self, file_path: str, collection_name: str = "default") -> Dict[str, Any]:
        """将单个文档添加到向量存储"""
        logger.info(f"开始将文档添加到向量存储，文件路径: {file_path}, 集合名: {collection_name}")
        try:
            # 加载文档
            documents = self.load_document(file_path)
            
            # 检查文档是否为空
            if not documents:
                logger.warning(f"文档加载后为空: {file_path}")
                return {
                    "success": False,
                    "message": "文档加载后为空，请检查文档内容"
                }
            
            # 分块文档
            splits = self.split_documents(documents)
            logger.info(f"文档分块完成，生成 {len(splits)} 个文档块")
            
            # 检查分块后是否为空
            if not splits:
                logger.warning(f"文档分块后为空: {file_path}")
                return {
                    "success": False,
                    "message": "文档分块后为空，请检查文档内容"
                }
            
            # 过滤空的文档块
            splits = [split for split in splits if split.page_content.strip()]
            logger.info(f"过滤空文档块后，剩余 {len(splits)} 个有效文档块")
            
            # 再次检查过滤后是否为空
            if not splits:
                logger.warning(f"文档分块过滤后为空: {file_path}")
                return {
                    "success": False,
                    "message": "文档分块过滤后为空，请检查文档内容"
                }
            
            # 获取或创建向量存储
            if collection_name in self.vector_stores:
                logger.info(f"使用现有向量存储，集合名: {collection_name}")
                vector_store = self.vector_stores[collection_name]
            else:
                logger.info(f"创建新的向量存储，集合名: {collection_name}")
                vector_store = self.create_vector_store(splits, collection_name)
                logger.info(f"新向量存储创建完成，文件已添加: {file_path}")
                return {
                    "success": True,
                    "message": f"文件已成功添加到向量存储 {collection_name}",
                    "document_count": len(splits),
                    "collection_name": collection_name
                }
            
            # 添加到向量存储
            logger.info(f"正在将 {len(splits)} 个文档块添加到向量存储: {collection_name}")
            vector_store.add_documents(splits)
            
            # 持久化向量存储
            logger.info(f"持久化向量存储: {collection_name}")
            vector_store.persist()
            
            logger.info(f"文件成功添加到向量存储: {file_path}, 集合名: {collection_name}")
            return {
                "success": True,
                "message": f"文件已成功添加到向量存储 {collection_name}",
                "document_count": len(splits),
                "collection_name": collection_name
            }
        except Exception as e:
            logger.error(f"添加文件到向量存储失败: {file_path}, 错误: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "message": f"添加文件到向量存储失败: {str(e)}"
            }
    
    def get_vector_store(self, collection_name: str = "default") -> Chroma:
        """获取向量存储实例"""
        logger.info(f"获取向量存储实例，集合名: {collection_name}")
        try:
            if collection_name in self.vector_stores:
                logger.info(f"从缓存获取向量存储实例，集合名: {collection_name}")
                return self.vector_stores[collection_name]
            
            # 尝试从磁盘加载
            vector_store_path = os.path.join(VECTOR_STORE_DIR, collection_name)
            if os.path.exists(vector_store_path):
                logger.info(f"从磁盘加载向量存储实例，集合名: {collection_name}")
                vector_store = Chroma(
                    collection_name=collection_name,
                    persist_directory=vector_store_path,
                    embedding_function=self.embedding_model
                )
                self.vector_stores[collection_name] = vector_store
                logger.info(f"向量存储实例加载成功，集合名: {collection_name}")
                return vector_store
            
            # 集合不存在且无法从磁盘加载，返回None
            logger.warning(f"向量存储实例不存在，集合名: {collection_name}")
            return None
        except Exception as e:
            logger.error(f"获取向量存储实例失败，集合名: {collection_name}, 错误: {str(e)}")
            return None
    
    def similarity_search(self, query: str, collection_name: str = "default", k: int = 4) -> List[Any]:
        """相似性搜索"""
        logger.info(f"开始相似性搜索，查询: {query[:50]}..., 集合名: {collection_name}, 返回数量: {k}")
        try:
            vector_store = self.get_vector_store(collection_name)
            if vector_store is None:
                logger.warning(f"向量存储不存在，无法执行相似性搜索，集合名: {collection_name}")
                return []
            
            results = vector_store.similarity_search(query, k=k)
            logger.info(f"相似性搜索完成，查询: {query[:50]}..., 返回 {len(results)} 个结果")
            return results
        except Exception as e:
            logger.error(f"相似性搜索失败，查询: {query[:50]}..., 错误: {str(e)}")
            # 检查是否是维度不匹配问题
            if "expecting embedding with dimension" in str(e) and "got" in str(e):
                logger.error(f"维度不匹配，可能是向量存储与当前嵌入模型的维度不一致")
                logger.error(f"当前嵌入模型维度: {self.embedding_model.dimensions}")
                # 尝试清空并重新创建向量存储
                logger.info(f"尝试删除并重新创建向量存储: {collection_name}")
                self.delete_collection(collection_name)
                logger.info(f"向量存储 {collection_name} 已删除，请重新上传文档")
            return []
    
    def get_rag_context(self, query: str, collection_name: str = "default", k: int = 4) -> str:
        """获取RAG上下文"""
        logger.info(f"获取RAG上下文，查询: {query[:50]}..., 集合名: {collection_name}, 返回数量: {k}")
        try:
            results = self.similarity_search(query, collection_name, k=k)
            context = "\n\n".join([result.page_content for result in results])
            logger.info(f"RAG上下文获取完成，查询: {query[:50]}..., 上下文长度: {len(context)} 字符")
            return context
        except Exception as e:
            logger.error(f"获取RAG上下文失败，查询: {query[:50]}..., 错误: {str(e)}")
            return ""
    
    def list_collections(self) -> List[str]:
        """列出所有向量存储集合"""
        logger.info("列出所有向量存储集合")
        try:
            collections = []
            if os.path.exists(VECTOR_STORE_DIR):
                for item in os.listdir(VECTOR_STORE_DIR):
                    item_path = os.path.join(VECTOR_STORE_DIR, item)
                    if os.path.isdir(item_path):
                        collections.append(item)
            logger.info(f"列出向量存储集合完成，共 {len(collections)} 个集合")
            return collections
        except Exception as e:
            logger.error(f"列出向量存储集合失败，错误: {str(e)}")
            return []
    
    def delete_collection(self, collection_name: str) -> bool:
        """删除向量存储集合"""
        logger.info(f"开始删除向量存储集合，集合名: {collection_name}")
        try:
            if collection_name in self.vector_stores:
                logger.info(f"从缓存删除向量存储集合，集合名: {collection_name}")
                del self.vector_stores[collection_name]
            
            # 删除磁盘上的文件
            import shutil
            collection_path = os.path.join(VECTOR_STORE_DIR, collection_name)
            if os.path.exists(collection_path):
                logger.info(f"从磁盘删除向量存储集合，集合名: {collection_name}")
                shutil.rmtree(collection_path)
                logger.info(f"向量存储集合删除成功，集合名: {collection_name}")
                return True
            
            logger.warning(f"向量存储集合不存在，无法删除，集合名: {collection_name}")
            return False
        except Exception as e:
            logger.error(f"删除向量存储集合失败，集合名: {collection_name}, 错误: {str(e)}")
            return False

# 创建全局RAG服务实例
rag_service = RAGService()
