# ============================================
# 文件作用：查询改写模块（Query Rewriting）
# 为什么需要查询改写：
#   用户提问方式五花八门——口语化、模糊、语气词多
#   知识库里的文档是正式书面语
#   改写 query 让用户表达更匹配文档风格，提升检索准确率
# ============================================
# 改写策略（PRD 12.5 节）：
# 1. 去口语化：去除语气词，转换口语为书面语
#    "那个...我想问问报销咋弄？" → "报销流程"
# 2. 查询扩写：增加关键业务术语和同义词
#    "报销" → "企业内部报销审批流程与标准"
# 3. query 分解：将复杂问题分解为多个子查询
#    "医保报销和出差报销有啥区别" → ["医保报销流程", "出差报销流程"]

from typing import Optional
from openai import AsyncOpenAI

from app.config import settings


# ============================================
# 查询改写 Prompt 模板
# ============================================
QUERY_REWRITE_PROMPT = """
你是一个企业内部知识库的搜索优化助手。请将用户的问题改写成更适合知识库检索的形式。

改写规则：
- 去除口语化表达（"那个"、"我想问"、"咋弄"等）
- 增加关键业务术语
- 保持语义完全不变
- 使用正式、简洁的语言
- 如果是复杂问题，用分号分隔多个子查询
- 直接输出改写结果，不要加额外说明

用户问题：{query}

改写结果："""


class QueryRewriter:
    """
    查询改写器
    使用 LLM 将用户的自然语言问题改写为更适合检索的形式

    为什么需要查询改写：
    - 用户习惯用口语提问，"那个报销啥时候能下来啊" vs "报销到账时间"
    - 向量检索对短 query 效果差，"报销" 5 个字的语义不如 "企业内部报销审批流程" 丰富
    - 改写后匹配知识库中文档的写作风格，相似度计算更准确

    为什么自建而不是用现成方案：
    - Prompt 模板是企业知识库领域知识注入的关键入口
    - 不同企业的业务术语不同，改写策略需要定制
    - 控制改写行为（如是否分解复杂问题）
    """

    def __init__(self):
        """
        初始化 QueryRewriter
        使用 OpenAI 兼容接口（支持 DeepSeek-V3 / GPT-4o / Qwen 等）
        """
        self.llm_client = AsyncOpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
        )

    async def rewrite(self, query: str) -> str:
        """
        改写用户查询

        处理流程：
        1. 检查是否需要改写（短查询或口语化程度高）
        2. 调用 LLM 进行改写
        3. 返回改写后的专业查询

        Args:
            query: 用户原始查询

        Returns:
            改写后的查询文本
        """
        # 如果查询很短（<= 3 个词），直接返回不需要改写
        # 短查询加上下文反而可能偏离原意
        if len(query.strip().split()) <= 3:
            return query.strip()

        prompt = QUERY_REWRITE_PROMPT.format(query=query)

        response = await self.llm_client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个搜索查询优化助手。请将用户问题改写为"
                    "更适合知识库检索的正式表述。",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=200,
            temperature=0.1,  # 低温度保证改写结果稳定
        )

        rewritten = response.choices[0].message.content or ""
        return rewritten.strip()
