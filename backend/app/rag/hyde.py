# ============================================
# 文件作用：HyDE（假设文档检索）模块
# 为什么需要 HyDE：
#   用户 query 可能非常简短（如"报销"）或口语化（如"报销咋弄？"）
#   直接用短 query 做向量检索效果不佳
#   HyDE 先生成「假设的理想文档片段」，再用该片段检索，效果显著提升
# ============================================
# 原理（PRD 12.4 节）：
# 1. 用 LLM 根据用户 query 生成假设文档片段
# 2. 用假设文档片段做向量检索（代替原始 query）
# 3. 假设文档包含更丰富的上下文，更容易匹配到相关文档
#
# 适用场景：
# - 用户 query 非常简短（< 5 个词）
# - 口语化表达与知识库风格不匹配
# - 冷启动阶段，向量库覆盖不足
#
# 注意：HyDE 增加一次 LLM 调用和一次 Embedding，延迟增加约 500ms~1s

from typing import Optional
from openai import AsyncOpenAI

from app.config import settings


# ============================================
# HyDE Prompt 模板
# 引导 LLM 生成信息密集的假设文档片段
# 要求：专业、客观、信息密集、直接输出
# ============================================
HYDE_PROMPT_TEMPLATE = """
你是一个企业内部知识库文档助手。请根据用户的问题，生成一段假设的知识库文档片段。

这段文档片段应该：
- 包含能够回答用户问题的关键信息
- 使用专业、客观、信息密集的风格
- 用第三人称陈述事实（如"公司规定..."而非"我建议..."）
- 直接输出文档内容，不要加额外说明

用户问题：{query}

假设的文档片段："""


class HyDEGenerator:
    """
    HyDE（Hypothetical Document Embeddings）假设文档检索器
    生成假设文档 → 向量化 → 用假设文档检索

    为什么自建而不是用 LangChain 的 HyDE：
    - 需要精细控制假设文档的生成风格和格式
    - Prompt 模板是企业知识库的领域知识注入点
    - 需要与企业专属的检索流水线深度集成
    """

    def __init__(self):
        """初始化 HyDE 生成器，使用 OpenAI 兼容接口"""
        self.llm_client = AsyncOpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
        )

    async def generate_hypothetical_document(self, query: str) -> str:
        """
        根据用户查询生成假设文档片段

        核心逻辑：
        1. 将用户 query 填入 HyDE Prompt 模板
        2. 调用 LLM 生成假设文档片段
        3. 该片段模拟了一个「理想的知识库文档段落」

        Args:
            query: 用户原始查询（可能简短或口语化）

        Returns:
            生成的假设文档片段，用于替代原始 query 做向量检索
        """
        prompt = HYDE_PROMPT_TEMPLATE.format(query=query)

        response = await self.llm_client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个专业的企业知识库文档撰写助手。"
                    "请根据用户问题生成客观、信息密集的文档片段。",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=500,  # 假设文档不需要太长
            temperature=0.3,  # 偏低温度保证事实性
        )

        hyde_doc = response.choices[0].message.content or ""
        return hyde_doc.strip()
