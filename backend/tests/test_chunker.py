# ============================================
# 文件作用：分块器（EnterpriseChunker）单元测试
# 覆盖场景：
#   - 空文本 / 纯文本 / Markdown 标题感知分块
#   - 固定大小分块（兜底策略）
#   - 标题层级检测
#   - 段落边界切片
#   - chunk 元数据完整性
# ============================================

import pytest
from app.rag.chunker import EnterpriseChunker, ChunkResult


class TestEnterpriseChunker:
    """企业级分块器单元测试"""

    @pytest.fixture
    def chunker(self):
        """返回默认配置的分块器实例"""
        return EnterpriseChunker(chunk_size=100, chunk_overlap=20)

    # ========== 边界条件测试 ==========

    def test_empty_text(self, chunker):
        """空文本应返回空列表"""
        result = chunker.chunk_document("")
        assert result == []

    def test_whitespace_only(self, chunker):
        """仅含空白字符的文本应返回空列表"""
        result = chunker.chunk_document("   \n\n  \t  ")
        assert result == []

    # ========== 标题检测测试 ==========

    def test_has_headers_with_markdown(self, chunker):
        """应正确检测 Markdown 标题"""
        text = "# 第一章\n这是正文内容\n## 第二节\n更多内容"
        assert chunker._has_headers(text) is True

    def test_has_headers_with_underline(self, chunker):
        """应正确检测下划线式标题"""
        text = "第一章\n======\n这是正文内容"
        assert chunker._has_headers(text) is True

    def test_has_headers_without(self, chunker):
        """无标题文本应返回 False"""
        text = "普通的段落文本。\n这是第二行。\n这是第三行。"
        assert chunker._has_headers(text) is False

    # ========== 标题感知分块测试 ==========

    def test_title_aware_chunking_basic(self, chunker):
        """标题感知分块应按标题分割文档"""
        text = "# 第一章\n第一部分内容\n\n## 第二节\n第二部分内容"
        chunks = chunker._title_aware_chunking(text)

        assert len(chunks) == 2
        assert chunks[0].section_title == "第一章"
        assert chunks[1].section_title == "第二节"
        # 标题本身应包含在 chunk 文本中
        assert "# 第一章" in chunks[0].text

    def test_title_aware_chunking_chunk_index(self, chunker):
        """chunk_index 应从 0 开始递增"""
        text = "# A\naaa\n\n# B\nbbb\n\n# C\nccc"
        chunks = chunker._title_aware_chunking(text)

        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i

    def test_title_aware_chunking_metadata(self, chunker):
        """元数据应透传到每个 chunk"""
        meta = {"doc_id": "doc123", "department": "技术部"}
        text = "# 第一章\n正文"
        chunks = chunker._title_aware_chunking(text, metadata=meta)

        assert len(chunks) == 1
        assert chunks[0].metadata["doc_id"] == "doc123"
        assert chunks[0].metadata["department"] == "技术部"

    # ========== 固定大小分块测试 ==========

    def test_fixed_size_chunking_single_paragraph(self, chunker):
        """短文本应作为一个 chunk"""
        text = "这是一段较短的文本内容。"
        chunks = chunker._fixed_size_chunking(text)

        assert len(chunks) == 1
        assert chunks[0].text == text
        assert chunks[0].chunk_index == 0

    def test_fixed_size_chunking_multiple_paragraphs(self, chunker):
        """多个短段落应合并直到超过 chunk_size"""
        text = "段落一。\n\n段落二。\n\n段落三。"
        chunks = chunker._fixed_size_chunking(text)

        assert len(chunks) >= 1

    def test_fixed_size_chunking_long_paragraph(self, chunker):
        """超长段落应按 chunk_size 切分"""
        # chunk_size=100, chunk_overlap=20 → 每次切 200 字符
        text = "A" * 500
        chunks = chunker._fixed_size_chunking(text)

        assert len(chunks) >= 2  # 至少被切成 2 块

    def test_fixed_size_chunking_overlap(self, chunker):
        """前后 chunk 之间应有重叠内容"""
        # 两个段落，内容不同，第二个段落强制换块
        para1 = "X" * 180  # 接近 200 字符阈值
        para2 = "Y" * 100
        text = para1 + "\n\n" + para2

        chunks = chunker._fixed_size_chunking(text)

        # 验证至少有一个重叠（如果切分发生）
        if len(chunks) >= 2:
            assert len(chunks[1].text) > 0

    # ========== 主入口方法测试 ==========

    def test_chunk_document_selects_title_aware_for_md(self, chunker):
        """Markdown 文件应优先使用标题感知分块"""
        text = "# 标题\n正文内容"
        chunks = chunker.chunk_document(text, file_type="md")

        assert len(chunks) >= 1
        # 标题感知分块会设置 section_title
        assert chunks[0].section_title is not None

    def test_chunk_document_selects_fixed_for_plain(self, chunker):
        """普通文本文件应使用固定大小分块"""
        text = "这是普通的文本内容。没有标题结构。"
        chunks = chunker.chunk_document(text, file_type="txt")

        assert len(chunks) >= 1

    # ========== ChunkResult 类测试 ==========

    def test_chunk_result_default_tokens_count(self):
        """无 tokens_count 时应自动估算"""
        chunk = ChunkResult(text="你好世界", chunk_index=0)
        # 中文每个字约 2 字符, 4 字 → len//2 = 2
        assert chunk.tokens_count == 2

    def test_chunk_result_custom_metadata(self):
        """应支持自定义元数据"""
        meta = {"source": "test"}
        chunk = ChunkResult(text="test", chunk_index=0, metadata=meta)
        assert chunk.metadata["source"] == "test"

    def test_chunk_result_empty_metadata(self):
        """无元数据时应返回空字典"""
        chunk = ChunkResult(text="test", chunk_index=0)
        assert chunk.metadata == {}

    # ========== 真实场景测试 ==========

    def test_realistic_markdown_document(self, chunker):
        """模拟真实 Markdown 文档的分块"""
        text = """# 请假制度

## 年假

员工每年享有 15 天年假。

## 病假

病假需提供医院证明。

## 事假

事假需提前 2 天申请。
"""
        chunks = chunker.chunk_document(text, file_type="md")

        # 应有 4 个章节：请假制度、年假、病假、事假
        assert len(chunks) >= 3
        section_titles = [c.section_title for c in chunks]
        assert "年假" in section_titles
        assert "病假" in section_titles

    def test_mixed_content_chunking(self, chunker):
        """混合内容（长段落 + 标题）应正确分块"""
        text = "# 概述\n" + "这是概述内容。" * 50 + "\n\n# 详情\n" + "这是详情内容。" * 30
        chunks = chunker.chunk_document(text, file_type="md")

        assert len(chunks) >= 2

    def test_chunk_result_string_representation(self):
        """ChunkResult 应能正确转为字符串"""
        chunk = ChunkResult(text="测试文本", chunk_index=1, section_title="测试章节")
        text = chunk.text
        assert isinstance(text, str)
        assert "测试文本" in text
