# ============================================
# 文件作用：Embedding 模型封装
# 使用 bge-large-zh-v1.5 将文本转为 1024 维向量
# 为什么自建 Embedder：
#   - 需要批处理优化（每批 32 条提升 GPU 利用率）
#   - 需要缓存 Embedding 结果避免重复计算
#   - 通过统一接口方便将来切换模型
# ============================================

import numpy as np
from typing import List, Optional
from sentence_transformers import SentenceTransformer

from app.config import settings


class EnterpriseEmbedder:
    """
    企业级文本向量化器
    将文本转换为语义向量，用于语义检索

    模型选型：BAAI/bge-large-zh-v1.5
    - 1024 维向量，在检索精度与存储成本之间取得最佳平衡
    - C-MTEB 中文排行榜长期 Top 3
    - 完全开源（MIT License），本地部署数据不出域

    为什么不用 text-embedding-3-small：
    - API 调用月费约 $200，本地部署边际成本趋近于零
    - 数据出域不符合金融/医疗行业合规要求
    """

    def __init__(self, model_name: Optional[str] = None):
        """
        Args:
            model_name: HuggingFace 模型名称，默认从配置读取
        """
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.batch_size = settings.EMBEDDING_BATCH_SIZE
        self.dimension = settings.EMBEDDING_DIMENSION
        self._model: Optional[SentenceTransformer] = None

    def _load_model(self):
        """
        延迟加载 Embedding 模型
        为什么延迟加载：模型约 2GB，首次加载需要 10-30 秒
        在第一次使用时才加载，避免冷启动时浪费资源
        """
        if self._model is None:
            print(f"正在加载 Embedding 模型: {self.model_name}...")
            self._model = SentenceTransformer(
                self.model_name,
                device="cpu",  # 默认 CPU，有 GPU 可改为 "cuda"
            )
            print("Embedding 模型加载完成")

    def embed(self, text: str) -> List[float]:
        """
        将单段文本转为向量

        Args:
            text: 输入文本

        Returns:
            1024 维 float 向量列表
        """
        self._load_model()
        # bge 系列在编码前需添加 instruction prefix 以提升检索效果
        # 参考：https://huggingface.co/BAAI/bge-large-zh-v1.5
        encoded_text = f"为这个句子生成表示以用于检索相关文章：{text}"
        embedding = self._model.encode(encoded_text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量将多段文本转为向量
        使用批处理提升 GPU 利用率，默认每批 32 条

        Args:
            texts: 文本列表

        Returns:
            向量列表，每个向量 1024 维
        """
        self._load_model()
        if not texts:
            return []

        # 为每段文本添加检索指令前缀
        encoded_texts = [
            f"为这个句子生成表示以用于检索相关文章：{t}" for t in texts
        ]
        embeddings = self._model.encode(
            encoded_texts,
            batch_size=self.batch_size,
            normalize_embeddings=True,
            show_progress_bar=True,
        )
        return [emb.tolist() for emb in embeddings]

    @property
    def embedding_dimension(self) -> int:
        """返回向量维度（bge-large-zh-v1.5 为 1024）"""
        return self.dimension
