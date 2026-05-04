# ============================================
# 文件作用：LLM 生成模块
# 负责将检索结果 + Prompt 拼接，调用 DeepSeek-V3 生成回答
# 支持流式输出（SSE）和多轮对话上下文管理
# ============================================
# 生成策略（PRD 5.6 节）：
# 1. System Prompt 固定：「仅基于提供的上下文回答」
# 2. 检索结果作为上下文拼接
# 3. 对话历史（最近 N 轮）保持上下文连贯
# 4. 流式输出（SSE）让用户更快看到首 Token

from typing import AsyncGenerator, List, Optional
from openai import AsyncOpenAI, AsyncStream
from openai.types.chat import ChatCompletionChunk

from app.config import settings
from app.rag.retriever import ScoredChunk


# ============================================
# System Prompt 模板
# 为什么这样设计：
# - 明确要求「仅基于上下文回答」防止 LLM 编造
# - 上下文中无相关信息时要求明确说「未找到」
# - 要求标注引用来源，便于用户核查
# ============================================
SYSTEM_PROMPT = """你是一个企业内部知识库助手，名称是「知问 KnowQuery」。

【核心规则 - 必须遵守】
1. 请仅基于以下「上下文内容」回答问题。不要使用你自己的知识。
2. 如果上下文中没有足够信息回答用户问题，请明确说「未找到相关信息」。
3. 回答中请标注引用来源，格式为 [来源：文档名称]。
4. 保持回答简洁、准确、有条理。
5. 使用中文回答，语气专业友善。

【上下文内容】
{context}

请基于以上上下文回答用户的问题。"""

# 用户消息前缀：将检索结果注入到 System Prompt 中
USER_PROMPT_TEMPLATE = """用户问题：{query}"""


class EnterpriseGenerator:
    """
    企业级 LLM 回答生成器

    为什么自建 Generator 而不是用 LangChain 的 LLMChain：
    - 需要精细控制 Prompt 模板，这是领域知识注入的关键
    - 需要精确管理对话上下文窗口（最近 N 轮）
    - 流式输出需要自定义 SSE 格式
    - Prompt 模板需支持热加载（P2 功能）

    LLM 选型：DeepSeek-V3（主力）
    - 中文能力与 GPT-4o 持平，价格仅为 1/10
    - 通过 OpenAI 兼容接口封装，可一行配置切换到 Qwen/GPT-4o
    """

    def __init__(self):
        """初始化生成器"""
        self.client = AsyncOpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
        )
        self.model = settings.LLM_MODEL
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE

    async def generate_stream(
        self,
        query: str,
        chunks: List[ScoredChunk],
        history: Optional[List[dict]] = None,
    ) -> AsyncGenerator[str, None]:
        """
        流式生成回答

        处理流程：
        1. 将检索到的文档块拼接为上下文
        2. 构造消息列表（System Prompt + 对话历史 + 当前问题）
        3. 调用 LLM 流式接口
        4. 逐 token yield 给前端 SSE

        Args:
            query: 用户问题
            chunks: 检索到的相关文档块（已重排）
            history: 对话历史列表，格式 [{"role": "user"/"assistant", "content": "..."}]

        Yields:
            逐 token 的回答文本片段
        """
        # 1. 拼接上下文：将 Top-N 文档块合并
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source_info = f"[来源：{chunk.doc_title or '未知文档'}"
            if chunk.section_title:
                source_info += f" → {chunk.section_title}"
            source_info += "]"
            context_parts.append(f"[上下文 {i}] {source_info}\n{chunk.text}")

        context = "\n\n---\n\n".join(context_parts)

        # 2. 构造消息列表
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(context=context),
            },
        ]

        # 添加对话历史（最近 N 轮）
        if history:
            # 只保留最近 settings.CONTEXT_WINDOW_SIZE 轮
            recent_history = history[-(settings.CONTEXT_WINDOW_SIZE * 2):]
            for msg in recent_history:
                if msg.get("role") in ("user", "assistant"):
                    messages.append({
                        "role": msg["role"],
                        "content": msg["content"],
                    })

        # 添加当前用户问题
        messages.append({
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(query=query),
        })

        # 3. 调用 LLM 流式接口
        stream: AsyncStream[ChatCompletionChunk] = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            stream=True,
        )

        # 4. 逐 token 返回
        async for chunk in stream:
            if chunk.choices and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content

    async def generate(
        self,
        query: str,
        chunks: List[ScoredChunk],
        history: Optional[List[dict]] = None,
    ) -> str:
        """
        非流式生成回答（同步版本）

        用于独立搜索页面等不需要流式输出的场景

        Args:
            query: 用户问题
            chunks: 检索到的相关文档块
            history: 对话历史

        Returns:
            完整的回答文本
        """
        # 拼接上下文（同流式版本）
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source_info = f"[来源：{chunk.doc_title or '未知文档'}"
            if chunk.section_title:
                source_info += f" → {chunk.section_title}"
            source_info += "]"
            context_parts.append(f"[上下文 {i}] {source_info}\n{chunk.text}")

        context = "\n\n---\n\n".join(context_parts)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(context=context),
            },
        ]

        if history:
            recent_history = history[-(settings.CONTEXT_WINDOW_SIZE * 2):]
            for msg in recent_history:
                if msg.get("role") in ("user", "assistant"):
                    messages.append({
                        "role": msg["role"],
                        "content": msg["content"],
                    })

        messages.append({
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(query=query),
        })

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            stream=False,
        )

        return response.choices[0].message.content or ""
