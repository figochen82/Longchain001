from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.prompts.few_shot import FewShotPromptTemplate

# 基础问答提示词模板
basic_qa_template = PromptTemplate(
    input_variables=["question"],
    template="你是一个智能助手，请回答以下问题：\n\n{question}\n\n请给出简洁明了的答案。"
)

# 技术支持提示词模板
tech_support_template = PromptTemplate(
    input_variables=["question"],
    template="你是一名技术支持专家，请分析以下技术问题并提供解决方案：\n\n{question}\n\n请按照以下结构回答：\n1. 问题分析\n2. 解决方案\n3. 操作步骤"
)

# 创意写作提示词模板
writing_template = PromptTemplate(
    input_variables=["topic", "style", "length"],
    template="请以{style}风格撰写一篇关于{topic}的文章，长度约{length}字。\n\n要求：\n- 内容新颖，观点明确\n- 结构清晰，层次分明\n- 语言流畅，符合所选风格"
)

# 多轮对话提示词模板
chat_template = ChatPromptTemplate.from_messages([
    ("system", "你是一个友好的智能助手，能够进行多轮对话。请根据上下文回答用户问题。"),
    ("human", "{input}"),
    ("ai", "{output}"),
    ("human", "{new_input}")
])

# 示例：小样本学习提示词模板
examples = [
    {"input": "如何学习Python？", "output": "学习Python可以分为以下几个步骤：1. 学习基础语法；2. 练习编程；3. 学习Python库；4. 项目实践。"},
    {"input": "如何学习Java？", "output": "学习Java可以分为以下几个步骤：1. 学习基础语法；2. 理解面向对象编程；3. 学习Java核心库；4. 项目实践。"}
]

# 小样本提示词模板
example_prompt = PromptTemplate(
    input_variables=["input", "output"],
    template="输入: {input}\n输出: {output}"
)

few_shot_template = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    prefix="请按照以下示例的格式回答问题：",
    suffix="输入: {question}\n输出:",
    input_variables=["question"]
)

# 获取提示词模板函数
def get_prompt_template(template_type, **kwargs):
    """
    根据模板类型获取对应的提示词模板
    
    Args:
        template_type (str): 模板类型
        **kwargs: 模板参数
        
    Returns:
        PromptTemplate: 提示词模板实例
    """
    templates = {
        "basic_qa": basic_qa_template,
        "tech_support": tech_support_template,
        "writing": writing_template,
        "chat": chat_template,
        "few_shot": few_shot_template
    }
    
    if template_type not in templates:
        raise ValueError(f"未知的模板类型: {template_type}")
    
    return templates[template_type]

# 测试代码
if __name__ == "__main__":
    try:
        # 测试基础问答模板
        basic_template = get_prompt_template("basic_qa")
        print(f"基础问答模板: {basic_template.format(question='什么是人工智能？')}")
        
        # 测试创意写作模板
        writing_template = get_prompt_template("writing")
        print(f"\n创意写作模板: {writing_template.format(topic='人工智能', style='科幻', length='500')}")
    except Exception as e:
        print(f"测试失败: {e}")