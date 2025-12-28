import time
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='app.log'
)
logger = logging.getLogger(__name__)

def timing_decorator(func):
    """
    计时装饰器，用于记录函数执行时间
    
    Args:
        func: 要装饰的函数
        
    Returns:
        装饰后的函数
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"函数 {func.__name__} 执行时间: {execution_time:.2f} 秒")
        return result
    return wrapper


def error_handler(func):
    """
    错误处理装饰器，用于捕获和记录函数执行过程中的错误
    
    Args:
        func: 要装饰的函数
        
    Returns:
        装饰后的函数
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"函数 {func.__name__} 执行错误: {e}")
            raise
    return wrapper


def validate_input(input_data, required_fields=None):
    """
    验证输入数据
    
    Args:
        input_data: 输入数据
        required_fields: 必需的字段列表
        
    Returns:
        bool: 验证结果
    """
    if not input_data:
        raise ValueError("输入数据不能为空")
    
    if required_fields:
        for field in required_fields:
            if field not in input_data:
                raise ValueError(f"缺少必需字段: {field}")
    
    return True


def format_response(response):
    """
    格式化响应数据
    
    Args:
        response: 响应数据
        
    Returns:
        str: 格式化后的响应
    """
    if isinstance(response, dict):
        return "\n".join([f"{key}: {value}" for key, value in response.items()])
    elif isinstance(response, list):
        return "\n".join([f"- {item}" for item in response])
    else:
        return str(response)

# 测试代码
if __name__ == "__main__":
    try:
        # 测试计时装饰器
        @timing_decorator
        def test_function():
            time.sleep(1)
            return "测试完成"
        
        result = test_function()
        print(f"测试结果: {result}")
        
        # 测试验证函数
        input_data = {"name": "测试", "value": 123}
        validate_input(input_data, ["name", "value"])
        print("输入验证通过")
        
        # 测试格式化函数
        response = {"status": "success", "message": "操作成功"}
        formatted_response = format_response(response)
        print(f"格式化响应: {formatted_response}")
    except Exception as e:
        print(f"测试失败: {e}")


def calculate_math_expression(expression: str) -> str:
    """
    数学表达式计算工具
    
    Args:
        expression: 数学表达式字符串，支持基本的加减乘除、幂运算和括号
        例如："2 + 3 * 4"，"(2 + 3) * 4"，"2 ^ 3 + 4"
    
    Returns:
        str: 计算结果
    """
    try:
        # 安全的数学表达式计算
        # 使用eval但限制可用的数学函数
        import math
        
        # 定义安全的命名空间
        safe_namespace = {
            "__builtins__": {
                "abs": abs,
                "round": round,
                "pow": pow,
                "max": max,
                "min": min,
            },
            "math": math,
        }
        
        # 替换常见的数学符号
        expression = expression.replace("^", "**")
        expression = expression.replace("×", "*")
        expression = expression.replace("÷", "/")
        
        # 计算表达式
        result = eval(expression, safe_namespace)
        
        # 格式化结果
        if isinstance(result, float):
            # 如果是整数，转换为整数格式
            if result.is_integer():
                result = int(result)
            else:
                # 否则保留4位小数
                result = round(result, 4)
        
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"