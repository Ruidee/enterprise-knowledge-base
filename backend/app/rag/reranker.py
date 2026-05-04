# ============================================
# 文件作用：Reranker 重排序模块
# 使用 bge-reranker-v2-m3 Cross-Encoder 对初筛结果重排
# 为什么需要 Reranker：
#   - 纯向量检索准确率通常 75~85%，加入 Reranker 后可提升至 88~93%
#   - Cross-Encoder 直接比较 query 和 chunk 的相关性，比双编码器更精确
#   - Reranker 是达成 90%+ 准确率最关键的一环（PRD 12.3 节）
# ============================================

from typing import List, Optional
from sentence_transformers import CrossEncoder

from app.config import settings
from app.rag.retriever import ScoredChunk


class EnterpriseReranker:
    """
    企业级重排序器
    使用 bge-reranker-v2-m3 Cross-Encoder 模型

    工作原理：
    - 初检（向量检索）返回 Top-20 候选
    - Reranker 对每个 (query, chunk) 对计算相关性分数
    - 按相关性分数重新排序，保留 Top-3~5

    为什么用 Cross-Encoder 而不是双编码器：
    - 双编码器（如 bge-large-zh-v1.5）将 query 和 chunk 分别编码后再算相似度
    - Cross-Encoder 将 query 和 chunk 拼接后一起编码，能捕捉更细粒度的交互信息
    - 代价是速度较慢，所以只对初检 Top-20 重排

    模型选型：BAAI/bge-reranker-v2-m3
    - 支持多语言，中英文混合查询无需切换
    - 与 bge-large-zh-v1.5 Embedding 模型评分分布天然一致
    - 单张 T4 GPU 对 Top-20 重排约 600ms
    """

    def __init__(self, model_name: Optional[str] = None):
        """
        Args:
            model_name: HuggingFace 模型名称，默认从配置读取
        """
        self.model_name = model_name or settings.RERANKER_MODEL
        self._model: Optional[CrossEncoder] = None

    def _load_model(self):
        """延迟加载 Reranker 模型"""
        if self._model is None:
            print(f"正在加载 Reranker 模型: {self.model_name}...")
            self._model = CrossEncoder(
                self.model_name,
                device="cpu",  # 默认 CPU，有 GPU 可改为 "cuda"
            )
            print("Reranker 模型加载完成")

    async def rerank(
        self,
        query: str,
        chunks: List[ScoredChunk],
        top_n: int = 5,
    ) -> List[ScoredChunk]:
        """
        对检索结果进行重排序

        流程：
        1. 为每个 (query, chunk) 对构造输入
        2. 用 Cross-Encoder 计算相关性分数
        3. 按分数降序排列
        4. 返回 Top-N

        Args:
            query: 用户原始查询
            chunks: 初检结果列表（通常 Top-20）
            top_n: 重排后保留的结果数（默认 5）

        Returns:
            重排后的 ScoredChunk 列表（按相关性降序）
        """
        if not chunks:
            return []

        self._load_model()

        # 构造 (query, chunk_text) 对
        pairs = [(query, chunk.text) for chunk in chunks]

        # Cross-Encoder 评分
        # 输出范围: 0~1，越大越相关
        scores = self._model.predict(pairs)

        # 将得分赋给对应的 chunk
        for i, chunk in enumerate(chunks):
            chunk.score = float(scores[i])

        # 按得分降序排列
        reranked = sorted(chunks, key=lambda x: x.score, reverse=True)

        # 返回 Top-N
        return reranked[:top_n]
