from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_classic.memory import ConversationBufferMemory

from models.siliconflow_model import get_siliconflow_model


def create_basic_chain(chain_type="basic_qa"):
    """
    创建基础调用链
    
    Args:
        chain_type: 链类型，可选值：basic_qa（基础问答）、tech_support（技术支持）、writing（创意写作）
    
    Returns:
        配置好的链函数
    """
    try:
        # 获取模型
        model = get_siliconflow_model()
        
        # 根据不同的链类型使用不同的模板
        if chain_type == "basic_qa":
            template = "请回答以下问题：\n{question}\n"
            prompt = PromptTemplate.from_template(template)
        elif chain_type == "tech_support":
            template = "作为一名技术支持专家，请详细解答以下技术问题：\n{question}\n"
            prompt = PromptTemplate.from_template(template)
        elif chain_type == "writing":
            template = "请根据以下主题创作一篇{style}风格的文章，字数要求{length}字左右：\n主题：{topic}\n"
            prompt = PromptTemplate.from_template(template)
        else:
            raise ValueError(f"不支持的链类型: {chain_type}")
        
        # 创建并返回链（使用新的LangChain 1.0+ API风格）
        chain = prompt | model | StrOutputParser()
        return chain
    except Exception as e:
        print(f"创建基础调用链失败: {e}")
        raise


def create_conversation_chain():
    """
    创建对话调用链
    
    Returns:
        配置好的对话链和记忆对象
    """
    try:
        # 获取模型
        model = get_siliconflow_model()
        
        # 创建对话模板
        template = """你是一个智能对话助手，请根据以下对话历史和当前用户输入进行回复：
        对话历史：
        {chat_history}
        当前用户输入：
        {input}
        回复：
        """
        
        # 创建提示模板
        prompt = PromptTemplate(
            input_variables=["chat_history", "input"],
            template=template
        )
        
        # 创建并返回链（使用新的LangChain 1.0+ API风格）和记忆对象
        chain = prompt | model | StrOutputParser()
        return chain, ConversationBufferMemory(memory_key="chat_history")
    except Exception as e:
        print(f"创建对话调用链失败: {e}")
        raise