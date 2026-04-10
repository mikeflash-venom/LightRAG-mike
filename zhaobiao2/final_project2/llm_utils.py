# from openai import OpenAI
#
# # 配置大语言模型
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# def check_with_llm(requirement_text, full_text, format_check=None):
#     """使用大语言模型检查条款"""
#     prompt = f"""
# 你是一名招标文件审核专家。
# 请判断以下投标文件内容是否满足招标条款要求：
# 条款要求: {requirement_text}
# 投标文件全文: {full_text}
#
# """
#     if format_check:
#         prompt += f"请特别检查是否包含以下关键字段: {', '.join(format_check)}，字段必须明确标注（例如 '完成时间: XXX'），格式需完整。如果不符合要求，请详细说明原因。\n"
#     prompt += """
# 请输出格式:
# ✅ 符合要求
# ❌ 不符合要求，并详细说明理由
# 只输出结果，不要其他解释。
# """
#     try:
#         response = client.chat.completions.create(
#             model="deepseek-chat",
#             messages=[
#                 {"role": "system", "content": "你是一名资深招标文件审核员"},
#                 {"role": "user", "content": prompt}
#             ],
#             max_tokens=500,
#             timeout=30
#         )
#         return response.choices[0].message.content.strip()
#     except Exception as e:
#         return f"❌ 检查失败: {e}"




from openai import OpenAI
from config_loader import get_openai_client

# 延迟初始化，在函数内部获取客户端
def get_client():
    """获取 OpenAI 客户端（支持动态配置）"""
    return get_openai_client()


def check_with_llm(requirement_text, full_text, format_check=None):
    """使用大语言模型检查条款"""
    prompt = f"""
你是一名招标文件审核专家，擅长分析表格内容。
请判断以下投标文件内容是否满足招标条款要求：
条款要求: {requirement_text}
投标文件内容: {full_text}

"""
    if format_check:
        prompt += f"""
请特别检查是否包含以下关键字段: {', '.join(format_check)}。
- 内容通常为表格，格式如“| 姓名 | 专业 | 职称 | ...”，检查“专业”列是否包含每个字段（例如“结构工程师”或“结构设计”）。
- 如果缺少某些字段，列出缺失的字段（如“绿化, 园建”）。
- 如果内容不是表格但包含人员信息，也需验证。
"""
    prompt += """
输出格式:
✅ 符合要求
❌ 不符合要求，写出不符合要求的原因
只输出结果，不要其他解释。
"""
    try:
        client = get_client()  # 获取动态配置的客户端
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名资深招标文件审核员，擅长分析表格内容，确保结果简洁且符合指定格式。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.7,
            timeout=30
        )
        result = response.choices[0].message.content.strip()
        print(f"llm_response=========== {result}")
        if not result.startswith(("✅", "❌")):
            return f"❌ LLM 返回格式错误: {result}"
        return result
    except Exception as e:
        return f"❌ 检查失败: {e}"










