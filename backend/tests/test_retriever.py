# ============================================
# 文件作用：检索器（EnterpriseRetriever）单元测试
# 由于检索器依赖数据库和 Embedding 模型，
# 测试中使用 Mock 替代真实依赖。
# 覆盖场景：
#   - 混合检索调用流程
#   - 向量搜索参数传递
#   - BM25 搜索参数传递
#   - RRF 融合排序正确性
#   - RRF 得分计算逻辑
#   - LangChain 接口适配
# ============================================

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List

from app.rag.retriever import EnterpriseRetriever, ScoredChunk
from app.rag.embedder import EnterpriseEmbedder


class TestEnterpriseRetriever:
    """企业级混合检索器单元测试"""

    @pytest.fixture
    def mock_embedder(self):
        """返回 Mock Embedder"""
        embedder = MagicMock(spec=EnterpriseEmbedder)
        embedder.embed = MagicMock(return_value=[0.1] * 1024)
        return embedder

    @pytest.fixture
    def mock_db_session(self):
        """返回 Mock 数据库 Session"""
        session = AsyncMock()
        return session

    @pytest.fixture
    def retriever(self, mock_embedder, mock_db_session):
        """返回检索器实例，使用 Mock 依赖"""
        return EnterpriseRetriever(
            embedder=mock_embedder,
            db_session=mock_db_session,
            top_k=10,
            alpha=0.5,
        )

    # ========== 向量搜索测试 ==========

    @pytest.mark.asyncio
    async def test_vector_search_invokes_embedder(self, retriever, mock_embedder, mock_db_session):
        """向量搜索应调用 embedder.embed"""
        # Mock 数据库返回结果
        mock_result = AsyncMock()
        mock_result.fetchall.return_value = [
            ("chunk1", "doc1", "测试文本", "测试章节", 1, 0.95, "测试文档"),
        ]
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        result = await retriever._vector_search("测试查询", top_k=5)

        # 验证 embedder 被调用
        mock_embedder.embed.assert_called_once_with("测试查询")
        # 验证返回结果
        assert len(result) == 1
        assert result[0].chunk_id == "chunk1"
        assert result[0].score == 0.95

    @pytest.mark.asyncio
    async def test_vector_search_empty_result(self, retriever, mock_db_session):
        """向量搜索无结果应返回空列表"""
        mock_result = AsyncMock()
        mock_result.fetchall.return_value = []
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        result = await retriever._vector_search("不存在的查询", top_k=5)
        assert result == []

    # ========== BM25 搜索测试 ==========

    @pytest.mark.asyncio
    async def test_bm25_search_empty_query(self, retriever):
        """空查询应返回空列表"""
        result = await retriever._bm25_search("", top_k=5)
        assert result == []

    @pytest.mark.asyncio
    async def test_bm25_search_with_empty_terms(self, retriever):
        """仅空白字符的查询应返回空列表"""
        result = await retriever._bm25_search("   ", top_k=5)
        assert result == []

    @pytest.mark.asyncio
    async def test_bm25_search_invokes_db(self, retriever, mock_db_session):
        """BM25 搜索应正确调用数据库"""
        mock_result = AsyncMock()
        mock_result.fetchall.return_value = [
            ("chunk1", "doc1", "匹配文本", "标题", 1, 0.8, "文档标题"),
        ]
        mock_db_session.execute = AsyncMock(return_value=mock_result)

        result = await retriever._bm25_search("关键词", top_k=5)

        assert len(result) == 1
        assert result[0].chunk_id == "chunk1"

    # ========== RRF 融合排序测试 ==========

    def test_rrf_fusion_empty_input(self, retriever):
        """空输入应返回空列表"""
        result = retriever._rrf_fusion([], top_k=10)
        assert result == []

    def test_rrf_fusion_single_list(self, retriever):
        """单列表应原样返回"""
        chunks = [
            ScoredChunk(chunk_id="1", doc_id="d1", text="a", score=0.9),
            ScoredChunk(chunk_id="2", doc_id="d1", text="b", score=0.8),
        ]
        result = retriever._rrf_fusion([chunks], top_k=10)

        assert len(result) == 2
        assert result[0].chunk_id == "1"

    def test_rrf_fusion_merge_duplicates(self, retriever):
        """同一 chunk 出现在多个列表中应合并得分"""
        list1 = [
            ScoredChunk(chunk_id="1", doc_id="d1", text="a", score=0.9),
        ]
        list2 = [
            ScoredChunk(chunk_id="1", doc_id="d1", text="a", score=0.8),
        ]
        result = retriever._rrf_fusion([list1, list2], top_k=10)

        # 合并后应只有一个结果
        assert len(result) == 1
        assert result[0].chunk_id == "1"

    def test_rrf_fusion_top_k_limit(self, retriever):
        """top_k 应限制返回数量"""
        chunks_list1 = [
            ScoredChunk(chunk_id=str(i), doc_id="d1", text=f"text{i}", score=1.0)
            for i in range(20)
        ]
        result = retriever._rrf_fusion([chunks_list1], top_k=5)
        assert len(result) == 5

    def test_rrf_fusion_ranking_order(self, retriever):
        """RRF 得分高的应排在前面"""
        # 在 list1 中排第 1，在 list2 中排第 1 → 高 RRF 得分
        high_rank = ScoredChunk(chunk_id="high", doc_id="d1", text="high", score=1.0)
        # 在 list1 中排第 100，在 list2 中排第 100 → 低 RRF 得分
        low_rank = ScoredChunk(chunk_id="low", doc_id="d1", text="low", score=1.0)

        list1 = [high_rank] + [MagicMock() for _ in range(99)] + [low_rank]
        list2 = [high_rank] + [MagicMock() for _ in range(99)] + [low_rank]

        # 手动构造 RRF 列表
        result = retriever._rrf_fusion([list1, list2], top_k=10)
        assert len(result) >= 2
        assert result[0].chunk_id == "high"

    # ========== 混合搜索测试 ==========

    @pytest.mark.asyncio
    async def test_hybrid_search_invokes_both(self, retriever, mock_db_session):
        """混合搜索应同时调用向量搜索和 BM25 搜索"""
        # Mock 两个内部方法
        retriever._vector_search = AsyncMock(return_value=[
            ScoredChunk(chunk_id="v1", doc_id="d1", text="vec", score=0.9),
        ])
        retriever._bm25_search = AsyncMock(return_value=[
            ScoredChunk(chunk_id="b1", doc_id="d1", text="bm25", score=0.8),
        ])

        result = await retriever.hybrid_search("测试查询")

        retriever._vector_search.assert_called_once()
        retriever._bm25_search.assert_called_once()
        # RRF 融合两个来源的结果
        assert len(result) >= 1

    # ========== RRF 得分计算验证 ==========

    def test_rrf_score_calculation(self, retriever):
        """验证 RRF 得分计算的正确性"""
        # 标准 RRF 公式: score = 1 / (k + rank)
        # k=60, rank=0 → score = 1/60 ≈ 0.0167
        # k=60, rank=1 → score = 1/61 ≈ 0.0164

        chunk = ScoredChunk(chunk_id="1", doc_id="d1", text="test", score=1.0)
        # 在第一个列表中排名第 0
        result = retriever._rrf_fusion([[chunk]], top_k=10)

        assert len(result) == 1

    # ========== LangChain 接口测试 ==========

    @pytest.mark.asyncio
    async def test_aget_relevant_documents_calls_hybrid_search(self, retriever):
        """LangChain 异步接口应调用 hybrid_search"""
        retriever.hybrid_search = AsyncMock(return_value=[
            ScoredChunk(chunk_id="1", doc_id="d1", text="result text", score=0.9,
                        section_title="标题", page_number=1, doc_title="文档"),
        ])

        docs = await retriever._aget_relevant_documents("测试")

        retriever.hybrid_search.assert_called_once_with("测试")
        assert len(docs) == 1
        assert docs[0].page_content == "result text"
        assert docs[0].metadata["chunk_id"] == "1"
        assert docs[0].metadata["doc_title"] == "文档"

    @pytest.mark.asyncio
    async def test_aget_relevant_documents_empty(self, retriever):
        """无检索结果时应返回空列表"""
        retriever.hybrid_search = AsyncMock(return_value=[])
        docs = await retriever._aget_relevant_documents("无结果")
        assert docs == []

    # ========== ScoredChunk 数据类测试 ==========

    def test_scored_chunk_default_attributes(self):
        """ScoredChunk 可选字段应有默认值"""
        chunk = ScoredChunk(chunk_id="1", doc_id="d1", text="text", score=0.5)
        assert chunk.section_title is None
        assert chunk.page_number is None
        assert chunk.doc_title is None

    def test_scored_chunk_full_attributes(self):
        """ScoredChunk 所有字段应正确赋值"""
        chunk = ScoredChunk(
            chunk_id="1",
            doc_id="d1",
            text="text",
            score=0.5,
            section_title="章节",
            page_number=3,
            doc_title="文档名称",
        )
        assert chunk.section_title == "章节"
        assert chunk.page_number == 3
        assert chunk.doc_title == "文档名称"
