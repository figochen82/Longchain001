#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实嵌入模型实现，支持国内模型
"""

import os
import sys

class RealEmbeddingModel:
    """真实嵌入模型，支持国内模型
    
    支持模型：
    - 国内模型：bge-base-zh-v1.5, bge-large-zh-v1.5 (中文优化)
    - 国外模型：all-MiniLM-L6-v2 (轻量级，适合CPU)
    
    维度：
    - bge-base-zh-v1.5: 768
    - bge-large-zh-v1.5: 1024
    - all-MiniLM-L6-v2: 384
    """
    
    def __init__(self, model_name: str = 'bge-base-zh-v1.5'):
        """初始化嵌入模型
        
        Args:
            model_name: 使用的模型名称，默认为国内模型'bge-base-zh-v1.5'
        """
        print(f"✅ 正在加载真实嵌入模型: {model_name}")
        
        # 国内推荐模型列表
        self.chinese_models = ['bge-base-zh-v1.5', 'bge-large-zh-v1.5', 'paraphrase-multilingual-MiniLM-L12-v2']
        
        # 预设模型维度
        self.model_dimensions = {
            'bge-base-zh-v1.5': 768,
            'bge-large-zh-v1.5': 1024,
            'all-MiniLM-L6-v2': 384,
            'paraphrase-multilingual-MiniLM-L12-v2': 384
        }
        
        # 尝试加载模型，如果失败则回退到模拟模型
        self.model = None
        self.dimensions = self.model_dimensions.get(model_name, 768)  # 默认使用中文模型维度
        
        try:
            # 设置环境变量，允许访问本地缓存
            os.environ['HF_HUB_OFFLINE'] = '1'  # 强制离线模式
            os.environ['HF_HUB_CACHE'] = './model_cache'  # 设置本地缓存目录
            
            # 尝试导入sentence-transformers
            from sentence_transformers import SentenceTransformer
            
            # 检查本地模型文件路径
            local_model_path = None
            if model_name == 'bge-base-zh-v1.5':
                # 直接使用本地模型文件路径
                local_model_path = './model_cache/models--BAAI--bge-base-zh-v1.5/snapshots/f03589ceff5aac7111bd60cfc7d497ca17ecac65'
                print(f"   正在使用本地模型路径加载模型: {local_model_path}")
            
            if local_model_path and os.path.exists(local_model_path):
                # 从本地文件路径加载模型
                self.model = SentenceTransformer(
                    local_model_path,
                    trust_remote_code=True,
                    device='cpu',  # 确保在CPU上运行
                    local_files_only=True,  # 只使用本地文件，不在线下载
                    use_auth_token=None  # 不需要认证令牌
                )
            else:
                # 尝试使用模型名称加载
                print(f"   正在从本地缓存加载模型: {model_name}")
                print(f"   模型缓存目录: {os.environ['HF_HUB_CACHE']}")
                
                self.model = SentenceTransformer(
                    model_name,
                    cache_folder='./model_cache',  # 设置本地缓存目录
                    trust_remote_code=True,
                    device='cpu',  # 确保在CPU上运行
                    local_files_only=True,  # 只使用本地文件，不在线下载
                    use_auth_token=None  # 不需要认证令牌
                )
            
            # 验证模型维度
            actual_dimensions = self.model.get_sentence_embedding_dimension()
            if actual_dimensions != self.dimensions:
                print(f"   注意：模型实际维度 {actual_dimensions} 与预设维度 {self.dimensions} 不一致，使用实际维度")
                self.dimensions = actual_dimensions
            
            print(f"✅ 真实嵌入模型加载完成 (维度: {self.dimensions})")
        except Exception as e:
            print(f"⚠️  真实嵌入模型加载失败，将使用模拟嵌入模型作为替代")
            print(f"   错误信息: {str(e)}")
            print(f"   建议检查网络连接或尝试使用其他国内模型")
            print(f"   推荐国内模型: {', '.join(self.chinese_models)}")
            # 回退到模拟嵌入模型
            self.model = None
            print(f"✅ 模拟嵌入模型初始化完成 (维度: {self.dimensions})")
    
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """生成文档嵌入向量
        
        Args:
            texts: 文档文本列表
            
        Returns:
            嵌入向量列表，每个向量是一个float列表
        """
        if self.model is not None:
            try:
                return self.model.encode(texts, convert_to_numpy=True).tolist()
            except Exception as e:
                print(f"⚠️  文档嵌入生成失败，使用随机向量作为替代")
                print(f"   错误信息: {str(e)}")
        
        # 回退到随机向量生成
        import random
        return [[random.random() for _ in range(self.dimensions)] for _ in texts]
    
    def embed_query(self, text: str) -> list[float]:
        """生成查询嵌入向量
        
        Args:
            text: 查询文本
            
        Returns:
            查询嵌入向量，一个float列表
        """
        if self.model is not None:
            try:
                return self.model.encode([text], convert_to_numpy=True).tolist()[0]
            except Exception as e:
                print(f"⚠️  查询嵌入生成失败，使用随机向量作为替代")
                print(f"   错误信息: {str(e)}")
        
        # 回退到随机向量生成
        import random
        return [random.random() for _ in range(self.dimensions)]