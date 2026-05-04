# ============================================
# 文件作用：对话服务
# 管理对话会话、消息、RAG 检索和 LLM 生成的全流程
# ============================================

import uuid
import time
from datetime import datetime
from typing import AsyncGenerator, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models.user import User
from app.models.document import Document
from app.models.chat import ChatSession, ChatMessage
from app.config import settings
from app.rag.retriever import EnterpriseRetriever, ScoredChunk
from app.rag.reranker import EnterpriseReranker
from app.rag.query_rewriter import QueryRewriter
from app.rag.hyde import HyDEGenerator
from app.rag.generator import EnterpriseGenerator
from app.rag.embedder import EnterpriseEmbedder
from app.core.exceptions import NotFoundException


class ChatService:
    """
    对话服务
    负责对话会话管理、RAG 检索、LLM 生成的全流程编排

    完整处理流水线（PRD 6.2 节）：
    1. 查询改写（Query Rewriting）
    2. 混合检索（向量 + BM25 双通道）
    3. RRF 融合排序
    4. Reranker 重排
    5. Prompt 拼接 + LLM 流式生成
    """

    def __init__(self, db: AsyncSession):
        """
        Args:
            db: 数据库会话
        """
        self.db = db
        self.embedder = EnterpriseEmbedder()
        self.retriever = EnterpriseRetriever(self.embedder, db)
        self.reranker = EnterpriseReranker()
        self.query_rewriter = QueryRewriter()
        self.hyde = HyDEGenerator()
        self.generator = EnterpriseGenerator()

    async def create_session(
        self, user_id: uuid.UUID, title: Optional[str] = None
    ) -> ChatSession:
        """
        创建新的对话会话

        Args:
            user_id: 用户 ID
            title: 对话标题（可选，默认为「新对话」）

        Returns:
            新创建的 ChatSession 对象
        """
        session = ChatSession(
            user_id=user_id,
            title=title or "新对话",
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def list_sessions(self, user_id: uuid.UUID) -> List[ChatSession]:
        """
        获取用户的所有活跃会话列表
        按更新时间降序排列（最近对话的排前面）

        Args:
            user_id: 用户 ID

        Returns:
            ChatSession 列表
        """
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.user_id == user_id)
            .where(ChatSession.is_active == True)
            .order_by(desc(ChatSession.updated_at))
            .limit(50)
        )
        return list(result.scalars().all())

    async def get_session(
        self, session_id: uuid.UUID, user_id: uuid.UUID
    ) -> ChatSession:
        """
        获取指定会话（带用户权限校验）

        Args:
            session_id: 会话 ID
            user_id: 用户 ID

        Returns:
            ChatSession 对象

        Raises:
            NotFoundException: 会话不存在或无权限
        """
        result = await self.db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == user_id,
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise NotFoundException("对话会话不存在")
        return session

    async def ask_stream(
        self,
        session_id: uuid.UUID,
        query: str,
        user_id: uuid.UUID,
    ) -> AsyncGenerator[str, None]:
        """
        提问并流式获取回答（核心 RAG 流程）

        完整处理链路（PRD 6.2 节员工提问流程）：
        1. 查询改写 — 将口语问题转为专业表述
        2. 混合检索 — 向量检索 + BM25 双通道并行
        3. RRF 融合排序 — 综合语义和关键词得分
        4. Reranker 重排 — Cross-Encoder 精排 Top-5
        5. 上下文拼接 — 检索结果 + 对话历史
        6. LLM 流式生成 — SSE 逐 token 返回

        Args:
            session_id: 对话会话 ID
            query: 用户问题
            user_id: 用户 ID

        Yields:
            SSE 格式的流式回答文本
        """
        # 0. 获取会话并记录开始时间
        session = await self.get_session(session_id, user_id)
        start_time = time.time()

        # 1. 保存用户消息到数据库
        user_msg = ChatMessage(
            session_id=session_id,
            role="user",
            content=query,
        )
        self.db.add(user_msg)
        await self.db.flush()

        # 2. 查询改写（P1 功能，当前返回 501）
        # P0 阶段先返回原始 query
        rewritten_query = query
        # rewritten_query = await self.query_rewriter.rewrite(query)

        # 3. 混合检索
        retrieval_start = time.time()
        results = await self.retriever.hybrid_search(
            rewritten_query, top_k=settings.RETRIEVAL_TOP_K
        )
        retrieval_latency = int((time.time() - retrieval_start) * 1000)

        # 4. Reranker 重排（P1 功能，当前使用简单排序）
        # P0 阶段先按得分降序排列
        reranked = sorted(results, key=lambda x: x.score, reverse=True)[
            : settings.RERANKER_TOP_N
        ]
        reranker_latency = 0
        # TODO: P1 阶段启用真正的 Reranker
        # rerank_start = time.time()
        # reranked = await self.reranker.rerank(rewritten_query, results, top_n=5)
        # reranker_latency = int((time.time() - rerank_start) * 1000)

        # 5. 获取对话历史
        history = await self._get_history(session_id)

        # 6. LLM 流式生成
        llm_start = time.time()
        full_response = ""
        async for token in self.generator.generate_stream(
            query=query,
            chunks=reranked,
            history=history,
        ):
            full_response += token
            yield token

        llm_latency = int((time.time() - llm_start) * 1000)
        total_latency = int((time.time() - start_time) * 1000)

        # 7. 保存 AI 回答到数据库
        assistant_msg = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=full_response,
            retrieved_chunks=[r.chunk_id for r in results if hasattr(r, 'chunk_id')],
            reranked_chunks=[r.chunk_id for r in reranked if hasattr(r, 'chunk_id')],
            latency_ms=total_latency,
        )
        self.db.add(assistant_msg)

        # 8. 更新会话时间
        session.updated_at = datetime.now()
        if session.title == "新对话" and query:
            # 用用户的第一句话作为对话标题（截取前 20 个字）
            session.title = query[:20] + ("..." if len(query) > 20 else "")

        await self.db.flush()

    async def _get_history(
        self, session_id: uuid.UUID
    ) -> List[dict]:
        """
        获取对话历史（最近 N 轮）
        用于保持多轮对话的上下文连贯性

        Args:
            session_id: 会话 ID

        Returns:
            消息列表，格式 [{"role": "user"/"assistant", "content": "..."}]
        """
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(settings.CONTEXT_WINDOW_SIZE * 2 + 2)  # +2 是当前消息
        )
        messages = list(result.scalars().all())

        # 按时间正序排列，去掉当前未完成的 user 消息
        history = []
        for msg in reversed(messages):
            if msg.role in ("user", "assistant") and msg.content:
                if msg.id != list(reversed(messages))[0].id:  # 跳过最近一条（当前提问）
                    history.append({
                        "role": msg.role,
                        "content": msg.content,
                    })

        # 只保留最近 CONTEXT_WINDOW_SIZE 轮（取最后 N*2 条）
        return history[-(settings.CONTEXT_WINDOW_SIZE * 2):]

    async def search(
        self,
        query: str,
        top_k: int = 10,
    ) -> List[ScoredChunk]:
        """
        独立搜索功能（不经过 LLM 生成）
        直接返回检索到的文档块

        Args:
            query: 搜索关键词
            top_k: 返回结果数量

        Returns:
            ScoredChunk 列表
        """
        results = await self.retriever.hybrid_search(query, top_k=top_k)
        reranked = sorted(results, key=lambda x: x.score, reverse=True)[:top_k]
        return reranked
