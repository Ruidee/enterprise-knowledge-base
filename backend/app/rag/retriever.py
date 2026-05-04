# ============================================
# 文件作用：混合检索器（核心检索模块）
# 融合向量语义检索 + BM25 关键词检索 + RRF 融合排序
# 通过 LangChain BaseRetriever 接口封装，兼容 LangChain 生态
# ============================================

import asyncio
import math
from typing import List, Optional, Tuple
from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document as LCDocument
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text as sql_text

from app.config import settings
from app.models.chunk import DocumentChunk
from app.rag.embedder import EnterpriseEmbedder


class ScoredChunk:
    """
    带得分的检索结果
    score 为余弦相似度（范围 [0,1]，越大越相关）

    Attributes:
        chunk_id: 文档块 ID
        doc_id: 所属文档 ID
        text: 文本内容
        score: 相似度得分
        section_title: 章节标题
        page_number: 页码
        doc_title: 文档标题
    """
    def __init__(
        self,
        chunk_id: str,
        doc_id: str,
        text: str,
        score: float,
        section_title: Optional[str] = None,
        page_number: Optional[int] = None,
        doc_title: Optional[str] = None,
    ):
        self.chunk_id = chunk_id
        self.doc_id = doc_id
        self.text = text
        self.score = score
        self.section_title = section_title
        self.page_number = page_number
        self.doc_title = doc_title


class EnterpriseRetriever(BaseRetriever):
    """
    企业级混合检索器
    继承 LangChain 的 BaseRetriever，兼容 LangChain 生态

    检索策略（PRD 12.6 节）：
    1. 向量语义检索（Top-K=20）— 按余弦相似度搜索
    2. BM25 关键词检索（Top-K=20）— PostgreSQL 内置 tsvector
    3. RRF 融合排序 — 综合语义和关键词得分
    4. （可选）Reranker 重排 — 在 reranker 模块中实现

    为什么自建 Retriever 而不是用 LangChain 的 VectorStoreRetriever：
    - 需要精细控制混合检索权重策略
    - 需要融合企业特有的过滤条件（部门、文档类型）
    - RRF 算法需要自定义实现
    """

    embedder: EnterpriseEmbedder = None
    db_session: AsyncSession = None
    top_k: int = settings.RETRIEVAL_TOP_K
    alpha: float = settings.HYBRID_SEARCH_ALPHA

    def __init__(
        self,
        embedder: EnterpriseEmbedder,
        db_session: AsyncSession,
        top_k: int = None,
        alpha: float = None,
    ):
        """
        Args:
            embedder: Embedding 模型实例
            db_session: 数据库会话
            top_k: 返回 Top-K 结果（默认 20）
            alpha: 向量检索权重（0~1），alpha=1 为纯语义，alpha=0 为纯 BM25
        """
        super().__init__()
        self.embedder = embedder
        self.db_session = db_session
        self.top_k = top_k or settings.RETRIEVAL_TOP_K
        self.alpha = alpha or settings.HYBRID_SEARCH_ALPHA

    async def hybrid_search(self, query: str, top_k: int = None) -> List[ScoredChunk]:
        """
        混合检索主方法：向量检索 + BM25 + RRF 融合

        为什么需要混合检索：
        - 向量检索擅长语义匹配，但对精确关键词（如"报销流程"）可能不够精确
        - BM25 擅长关键词精确匹配，但无法理解同义词和上下文
        - 两者融合 = 语义理解 + 精确匹配 = 最佳效果

        Args:
            query: 用户查询
            top_k: 返回结果数量

        Returns:
            ScoredChunk 列表，按 RRF 得分降序排列
        """
        top_k = top_k or self.top_k

        # 并行执行向量检索和 BM25 检索
        vector_results, bm25_results = await asyncio.gather(
            self._vector_search(query, top_k * 2),  # 多取一些给 RRF 融合
            self._bm25_search(query, top_k * 2),
        )

        # RRF 融合排序
        fused_results = self._rrf_fusion(
            [vector_results, bm25_results],
            top_k=top_k,
        )

        return fused_results

    async def _vector_search(
        self, query: str, top_k: int
    ) -> List[ScoredChunk]:
        """
        向量语义检索
        将 query 向量化后，在 pgvector 中执行余弦距离搜索
        使用 SQL 的 <=> 操作符计算余弦距离

        核心 SQL:
            SELECT ... FROM document_chunks
            ORDER BY embedding <=> :query_vec
            LIMIT :k

        Args:
            query: 用户查询文本
            top_k: 返回结果数量

        Returns:
            ScoredChunk 列表
        """
        # 将 query 转为向量
        query_vec = await asyncio.get_event_loop().run_in_executor(
            None, self.embedder.embed, query
        )

        # 执行 pgvector 余弦距离搜索（<=> 操作符）
        sql = sql_text("""
            SELECT
                dc.id,
                dc.doc_id,
                dc.text,
                dc.section_title,
                dc.page_number,
                d.title as doc_title,
                1 - (dc.embedding <=> :query_vec::vector) as similarity
            FROM document_chunks dc
            JOIN documents d ON d.id = dc.doc_id
            WHERE d.status = 'indexed'
            ORDER BY dc.embedding <=> :query_vec::vector
            LIMIT :k
        """)

        result = await self.db_session.execute(
            sql,
            {
                "query_vec": str(query_vec),
                "k": top_k,
            },
        )
        rows = result.fetchall()

        return [
            ScoredChunk(
                chunk_id=str(row[0]),
                doc_id=str(row[1]),
                text=row[2],
                score=float(row[5]),  # similarity
                section_title=row[3],
                page_number=row[4],
                doc_title=row[6],
            )
            for row in rows
        ]

    async def _bm25_search(
        self, query: str, top_k: int
    ) -> List[ScoredChunk]:
        """
        BM25 关键词检索
        使用 PostgreSQL 内置的全文检索（tsvector + ts_rank）
        中文分词依赖 pg_bigm 或默认的简单分词

        Args:
            query: 用户查询文本
            top_k: 返回结果数量

        Returns:
            ScoredChunk 列表
        """
        # 将查询转为 PostgreSQL tsquery 格式
        # 用空格分词，每个词用 & 连接（AND 逻辑）
        query_terms = " & ".join(query.strip().split())
        if not query_terms:
            return []

        sql = sql_text("""
            SELECT
                dc.id,
                dc.doc_id,
                dc.text,
                dc.section_title,
                dc.page_number,
                d.title as doc_title,
                ts_rank(
                    to_tsvector('simple', coalesce(dc.text, '')),
                    to_tsquery('simple', :query_terms)
                ) as rank_score
            FROM document_chunks dc
            JOIN documents d ON d.id = dc.doc_id
            WHERE d.status = 'indexed'
                AND to_tsvector('simple', coalesce(dc.text, '')) @@
                    to_tsquery('simple', :query_terms)
            ORDER BY rank_score DESC
            LIMIT :k
        """)

        result = await self.db_session.execute(
            sql,
            {
                "query_terms": query_terms,
                "k": top_k,
            },
        )
        rows = result.fetchall()

        return [
            ScoredChunk(
                chunk_id=str(row[0]),
                doc_id=str(row[1]),
                text=row[2],
                score=float(row[6]),  # rank_score
                section_title=row[3],
                page_number=row[4],
                doc_title=row[7],
            )
            for row in rows
        ]

    def _rrf_fusion(
        self,
        result_lists: List[List[ScoredChunk]],
        top_k: int = 20,
        k_constant: int = 60,
    ) -> List[ScoredChunk]:
        """
        RRF（Reciprocal Rank Fusion）融合排序算法

        为什么用 RRF 而不是加权平均：
        - 不同检索方式的得分分布不同，直接加权平均不合理
        - RRF 基于排名而非得分，对不同检索方式的得分分布不敏感
        - RRF 对异常值更鲁棒

        算法：
        score(d) = Σ(1 / (k + rank_i(d)))
        其中 k=60 是经验值，k 越大排名的影响越小

        Args:
            result_lists: 多个检索器的结果列表
            top_k: 最终返回结果数
            k_constant: RRF 常数（默认 60）

        Returns:
            融合排序后的 ScoredChunk 列表
        """
        # 收集所有结果并计算 RRF 得分
        chunk_scores: dict[str, Tuple[float, ScoredChunk]] = {}

        for rank_list in result_lists:
            for rank, chunk in enumerate(rank_list):
                chunk_id = chunk.chunk_id
                # RRF 得分累加
                rrf_score = 1.0 / (k_constant + rank)
                if chunk_id in chunk_scores:
                    existing_score, existing_chunk = chunk_scores[chunk_id]
                    chunk_scores[chunk_id] = (
                        existing_score + rrf_score,
                        chunk,
                    )
                else:
                    chunk_scores[chunk_id] = (rrf_score, chunk)

        # 按 RRF 得分降序排列
        sorted_chunks = sorted(
            chunk_scores.values(),
            key=lambda x: x[0],
            reverse=True,
        )

        # 返回 Top-K
        return [chunk for score, chunk in sorted_chunks[:top_k]]

    def _get_relevant_documents(self, query: str) -> List[LCDocument]:
        """
        LangChain BaseRetriever 接口实现
        同步版本，实际使用 async 版本 _aget_relevant_documents

        Args:
            query: 用户查询

        Returns:
            LangChain Document 列表
        """
        raise NotImplementedError("请使用异步版本")

    async def _aget_relevant_documents(self, query: str) -> List[LCDocument]:
        """
        LangChain BaseRetriever 异步接口实现
        将 ScoredChunk 转为 LangChain Document 格式

        Args:
            query: 用户查询

        Returns:
            LangChain Document 列表
        """
        results = await self.hybrid_search(query)
        return [
            LCDocument(
                page_content=r.text,
                metadata={
                    "chunk_id": r.chunk_id,
                    "doc_id": r.doc_id,
                    "score": r.score,
                    "section_title": r.section_title,
                    "page_number": r.page_number,
                    "doc_title": r.doc_title,
                },
            )
            for r in results
        ]
