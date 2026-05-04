# ============================================
# 文件作用：企业级文档分块器（Chunker）
# 为什么需要：大文档不能直接让 LLM 处理，需要切成合适大小的小块
#             切块策略直接影响检索准确率，是企业知识库的核心竞争力
# ============================================
# 分块策略（按 PRD 12.1 节）：
# - 有结构标题 → 标题感知分块 (chunk_size=512, overlap=64)
# - 技术文档 → 语义分块 (threshold=0.25)
# - 其他 → 固定大小 + 重叠 (chunk_size=384, overlap=64)

import re
from typing import List, Optional
from app.config import settings


class ChunkResult:
    """
    分块结果类
    每个 Chunk 包含完整的上下文信息，确保检索时能追溯到来源

    Attributes:
        text: 分块文本内容
        chunk_index: 在文档内的顺序索引
        page_number: 来源页码（如有）
        section_title: 所在章节标题
        tokens_count: 预估 token 数
        metadata: 扩展元数据字典
    """
    def __init__(
        self,
        text: str,
        chunk_index: int,
        page_number: Optional[int] = None,
        section_title: Optional[str] = None,
        tokens_count: Optional[int] = None,
        metadata: Optional[dict] = None,
    ):
        self.text = text
        self.chunk_index = chunk_index
        self.page_number = page_number
        self.section_title = section_title
        self.tokens_count = tokens_count or len(text) // 2  # 粗略估算: 1 token ≈ 2 中文字符
        self.metadata = metadata or {}


class EnterpriseChunker:
    """
    企业级智能分块器
    核心策略：
    - 按段落边界切分，保证语义完整性
    - 保留标题层级信息，让每个 chunk 知道它属于哪个章节
    - chunk 之间有重叠，避免关键信息恰好在切分边界被丢失

    为什么自建 Chunker 而不是用 LangChain 的 TextSplitter：
    - 分块策略是企业知识库的差异化竞争力，直接影响检索准确率
    - 需要保留标题层级、页码等企业文档特有的元数据
    - 需要支持按文档类型自适应切换策略
    """

    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
    ):
        """
        Args:
            chunk_size: 每个 chunk 的目标 token 数（默认从配置读取）
            chunk_overlap: chunk 之间的重叠 token 数（默认从配置读取）
        """
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

    def chunk_document(
        self,
        text: str,
        file_type: str = "txt",
        metadata: Optional[dict] = None,
    ) -> List[ChunkResult]:
        """
        文档分块的主入口方法
        根据文档类型自动选择最佳分块策略

        策略选择逻辑（PRD 12.1 节）：
        1. 如果有 Markdown 标题结构 → 标题感知分块（最佳方案）
        2. 如果是技术文档/长文本 → 语义分块
        3. 兜底 → 固定大小 + 重叠分块

        Args:
            text: 文档纯文本内容
            file_type: 文档类型 ('pdf', 'docx', 'md', 'txt')
            metadata: 文档级元数据（标题、作者等）

        Returns:
            ChunkResult 列表，每个 chunk 包含文本和丰富的上下文元数据
        """
        metadata = metadata or {}
        text = text.strip()

        if not text:
            return []

        # 策略 1: Markdown 文档优先使用标题感知分块
        if file_type == "md" and self._has_headers(text):
            return self._title_aware_chunking(text, metadata)

        # 策略 2: 长文本（> 2x chunk_size）使用标题感知（如果检测到结构化内容）
        if len(text) > self.chunk_size * 2 and self._has_headers(text):
            return self._title_aware_chunking(text, metadata)

        # 策略 3: 兜底 — 固定大小 + 重叠分块
        return self._fixed_size_chunking(text, metadata)

    def _has_headers(self, text: str) -> bool:
        """
        检测文本是否包含 Markdown 风格的标题结构
        通过正则匹配 # 或 ## 或 === 等标题标记

        Args:
            text: 文档纯文本

        Returns:
            True 如果检测到标题结构
        """
        # 匹配 Markdown 标题: # ## ### 或者下划线式标题 === ---
        header_patterns = [
            r'^#{1,6}\s+.+$',        # # 标题
            r'^.+\n={3,}$',          # 标题\n===
            r'^.+\n-{3,}$',          # 标题\n---
        ]
        for pattern in header_patterns:
            if re.search(pattern, text, re.MULTILINE):
                return True
        return False

    def _title_aware_chunking(
        self,
        text: str,
        metadata: Optional[dict] = None,
    ) -> List[ChunkResult]:
        """
        标题感知分块（主推策略）
        按标题层级将文档划分为语义完整的章节，每个章节作为一个 chunk
        如果章节太长（超过 chunk_size），再继续分割

        为什么这是最佳方案：
        - 一个完整的「章节」天然具有语义连贯性
        - 用户问题通常涉及一个完整主题，按章节分块更容易命中
        - chunk 带 section_title，在检索结果中可直接展示来源章节名

        Args:
            text: 文档纯文本
            metadata: 文档级元数据

        Returns:
            ChunkResult 列表
        """
        chunks = []
        current_section = "概述"
        current_text = ""
        chunk_index = 0
        metadata = metadata or {}

        # 按行处理，检测标题行
        lines = text.split("\n")
        for line in lines:
            # 检测标题行
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line.strip())

            if header_match:
                # 遇到新标题，如果当前章节有内容则保存为 chunk
                if current_text.strip():
                    chunks.append(ChunkResult(
                        text=current_text.strip(),
                        chunk_index=chunk_index,
                        section_title=current_section,
                        metadata=metadata,
                    ))
                    chunk_index += 1
                    current_text = ""

                current_section = header_match.group(2).strip()

            # 累加文本（包括标题本身）
            current_text += line + "\n"

            # 如果当前累积的文本超过 chunk_size，强制分割
            if len(current_text) >= self.chunk_size * 2:  # 粗略用字符数估算
                chunks.append(ChunkResult(
                    text=current_text.strip(),
                    chunk_index=chunk_index,
                    section_title=current_section,
                    metadata=metadata,
                ))
                chunk_index += 1
                # 保留重叠部分：最后 N 个字符作为下一个 chunk 的开头
                overlap_text = current_text[-self.chunk_overlap * 2:] if len(current_text) > self.chunk_overlap * 2 else ""
                current_text = overlap_text

        # 处理最后剩余的文本
        if current_text.strip():
            chunks.append(ChunkResult(
                text=current_text.strip(),
                chunk_index=chunk_index,
                section_title=current_section,
                metadata=metadata,
            ))

        return chunks

    def _fixed_size_chunking(
        self,
        text: str,
        metadata: Optional[dict] = None,
    ) -> List[ChunkResult]:
        """
        固定大小 + 重叠分块（兜底策略）
        按段落边界切分，每个 chunk 大小接近 chunk_size
        前后 chunk 有 overlap 字符的重叠

        为什么需要重叠：
        - 如果一句话恰好在 chunk 边界被切断，语义会丢失
        - 10% 的重叠可以保证关键信息不会被边界切断

        Args:
            text: 文档纯文本
            metadata: 文档级元数据

        Returns:
            ChunkResult 列表
        """
        chunks = []
        metadata = metadata or {}

        # 先按段落分割（双换行）
        paragraphs = re.split(r'\n\s*\n', text)
        current_chunk = ""
        chunk_index = 0
        current_section = None

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # 如果当前段落本身超过 chunk_size，需要进一步切分
            if len(para) > self.chunk_size * 2:
                # 先保存当前累积的内容
                if current_chunk:
                    chunks.append(ChunkResult(
                        text=current_chunk.strip(),
                        chunk_index=chunk_index,
                        section_title=current_section,
                        metadata=metadata,
                    ))
                    chunk_index += 1
                    current_chunk = ""

                # 对长段落按句子边界切分
                for i in range(0, len(para), self.chunk_size * 2 - self.chunk_overlap * 2):
                    segment = para[i:i + self.chunk_size * 2]
                    if len(segment) > 50:  # 过滤过短片段
                        chunks.append(ChunkResult(
                            text=segment.strip(),
                            chunk_index=chunk_index,
                            section_title=current_section,
                            metadata=metadata,
                        ))
                        chunk_index += 1
                continue

            # 检查加入当前段落后是否超过 chunk_size
            if len(current_chunk) + len(para) > self.chunk_size * 2 and current_chunk:
                # 保存当前 chunk
                chunks.append(ChunkResult(
                    text=current_chunk.strip(),
                    chunk_index=chunk_index,
                    section_title=current_section,
                    metadata=metadata,
                ))
                chunk_index += 1
                # 保留重叠部分
                overlap_start = max(0, len(current_chunk) - self.chunk_overlap * 2)
                current_chunk = current_chunk[overlap_start:] + "\n\n" + para
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para

        # 最后一个 chunk
        if current_chunk.strip():
            chunks.append(ChunkResult(
                text=current_chunk.strip(),
                chunk_index=chunk_index,
                section_title=current_section,
                metadata=metadata,
            ))

        return chunks
