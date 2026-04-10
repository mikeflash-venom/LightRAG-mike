# # check_bid_full.py
#
# from docx import Document
# import re
# from openai import OpenAI
#
# # -------------------- 配置大语言模型 --------------------
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# # -------------------- 招标条款 --------------------
# BID_REQUIREMENTS = [
#     {"条款号":"3.1.1（1）", "要求":"投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号":"3.1.1（2）", "要求":"设计费用清单必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（3）", "要求":"法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
#     {"条款号":"3.1.1（4）", "要求":"法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号":"3.1.1（7）", "要求":"投标人概况必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（8）", "要求":"投标人近年财务状况表必须提供。"},
#     {"条款号":"3.1.1（9）", "要求":"投标人类似业绩必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（10）", "要求":"投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（11）", "要求":"项目负责人必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（13）", "要求":"其他人员汇总表必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（14）", "要求":"设计质量、进度、后期服务保证措施必须提供。"},
#     {"条款号":"3.1.1（15）", "要求":"投标人必须按规定格式提供《投标人没有被限制或取消投标资格的承诺函》，并加盖电子印章。"},
#     {"条款号":"3.1.1（16）", "要求":"设计方案必须提供。"},
#     {"条款号":"3.2.4", "要求":"投标报价不得高于最高投标限价3500000.00元。", "数值限制": 3500000.00},
#     {"条款号":"3.4.2", "要求":"投标人缴纳的投标保证金满足招标文件规定。"},
#     {"条款号":"-", "要求":"设计服务期限必须满足招标文件要求。"},
#     {"条款号":"-", "要求":"投标人无违反《禁止投标人串标、弄虚作假投标特别条款》的行为。"}
# ]
#
# # -------------------- 工具函数 --------------------
# def read_docx(file_path):
#     """读取 Word 文件，返回全文本"""
#     doc = Document(file_path)
#     full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
#     return "\n".join(full_text)
#
# def split_by_catalog(text, catalog):
#     """根据目录标题进行分区"""
#     sections = {}
#     for i, title in enumerate(catalog):
#         # 使用正则匹配标题位置
#         pattern = re.escape(title)
#         match = list(re.finditer(pattern, text))
#         if not match:
#             continue
#         start = match[0].start()
#         if i+1 < len(catalog):
#             # 下一章的起始位置
#             next_match = list(re.finditer(re.escape(catalog[i+1]), text))
#             end = next_match[0].start() if next_match else len(text)
#         else:
#             end = len(text)
#         sections[title] = text[start:end].strip()
#     return sections
#
# def extract_bid_amount(text):
#     """从文本中提取投标总报价"""
#     pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
#     match = re.search(pattern, text)
#     if match:
#         return float(match.group(1).replace(",", ""))
#     return None
#
# def check_with_llm(requirement_text, bid_text):
#     """使用大语言模型检查条款"""
#     prompt = f"""
# 你是一名招标文件审核专家。
# 请判断以下投标文件内容是否满足招标条款要求：
# 条款要求: {requirement_text}
# 投标文件内容: {bid_text}
#
# 请输出格式:
# ✅ 符合要求
# ❌ 不符合要求，并简述理由
# 只输出结果，不要其他解释。
# """
#     try:
#         response = client.chat.completions.create(
#             model="deepseek-chat",
#             messages=[
#                 {"role": "system", "content": "你是一名资深招标文件审核员"},
#                 {"role": "user", "content": prompt}
#             ],
#             max_tokens=300,
#             timeout=30
#         )
#         return response.choices[0].message.content.strip()
#     except Exception as e:
#         return f"❌ 检查失败: {e}"
#
# # -------------------- 主检查函数 --------------------
# def check_bid(file_path, catalog):
#     print(f"进入 check_bid，文件： {file_path}")
#     text = read_docx(file_path)
#     print("准备 split_by_catalog ...")
#     try:
#         sections = split_by_catalog(text, catalog)
#         print(f"分区完成，数量： {len(sections)}")
#     except Exception as e:
#         print(f"❌ split_by_catalog 出错: {e}")
#         return []
#
#     report = []
#
#     for title, content in sections.items():
#         print(f"正在检查章节: {title} (内容长度: {len(content)} 字符)")
#         for req in BID_REQUIREMENTS:
#             条款号 = req.get("条款号", "-")
#             要求 = req.get("要求", "")
#             数值限制 = req.get("数值限制", None)
#
#             # 数值条款直接比较
#             if 数值限制 is not None:
#                 bid_amount = extract_bid_amount(content)
#                 if bid_amount is None:
#                     status = "❌ 未找到投标总报价"
#                 elif bid_amount > 数值限制:
#                     status = f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}"
#                 else:
#                     status = f"✅ 投标报价 {bid_amount} 符合要求"
#             else:
#                 # 使用 LLM 检查
#                 status = check_with_llm(要求, content)
#
#             report.append({
#                 "章节": title,
#                 "条款号": 条款号,
#                 "要求": 要求,
#                 "结果": status,
#                 "文件片段": content[:200]  # 前200字符
#             })
#     return report
#
# # -------------------- 运行示例 --------------------
# if __name__ == "__main__":
#     catalog = [
#         "1、投标承诺书","2、设计费用清单","3、法定代表人身份证明书",
#         "4、法定代表人授权委托书","5、联合体协议书","6、联合体主办方证明书",
#         "7、投标人概况","8、投标人近年财务状况表","9、投标人类似业绩表",
#         "10、投标人近年发生的诉讼及仲裁情况","11、项目负责人",
#         "12、主要专业设计负责人","13、其他人员汇总表",
#         "14、设计质量、进度、后期服务保证措施","15、其他相关资料"
#     ]
#
#     file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
#     results = check_bid(file_path, catalog)
#
#     # 输出报告
#     for item in results:
#         print("章节:", item["章节"])
#         print("条款:", item["条款号"])
#         print("要求:", item["要求"])
#         print("结果:", item["结果"])
#         print("文件片段:", item["文件片段"])
#         print("-"*50)



# check_bid_by_requirement.py

# check_bid_full_llm.py

# from docx import Document
# import re
# from openai import OpenAI
#
# # -------------------- 配置大语言模型 --------------------
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# # -------------------- 招标条款 --------------------
# BID_REQUIREMENTS = [
#     {"条款号":"3.1.1（1）", "要求":"投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号":"3.1.1（2）", "要求":"设计费用清单必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（3）", "要求":"法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
#     {"条款号":"3.1.1（4）", "要求":"法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号":"3.1.1（7）", "要求":"投标人概况必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（8）", "要求":"投标人近年财务状况表必须提供。"},
#     {"条款号":"3.1.1（9）", "要求":"投标人类似业绩必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（10）", "要求":"投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（11）", "要求":"项目负责人必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（13）", "要求":"其他人员汇总表必须按招标文件规定格式完整提供。"},
#     {"条款号":"3.1.1（14）", "要求":"设计质量、进度、后期服务保证措施必须提供。"},
#     {"条款号":"3.1.1（15）", "要求":"投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号":"3.1.1（16）", "要求":"设计方案必须提供。"},
#     {"条款号":"3.2.4", "要求":"投标报价不得高于最高投标限价3500000.00元。", "数值限制": 3500000.00},
#     {"条款号":"3.4.2", "要求":"投标人缴纳的投标保证金满足招标文件规定。"},
#     {"条款号":"-", "要求":"设计服务期限必须满足招标文件要求。"},
#     {"条款号":"-", "要求":"投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。"}
# ]
#
# # -------------------- 工具函数 --------------------
# def read_docx(file_path):
#     """读取Word文件，返回全文文本"""
#     doc = Document(file_path)
#     full_text = []
#     for para in doc.paragraphs:
#         text = para.text.strip()
#         if text:
#             full_text.append(text)
#     return "\n".join(full_text)
#
# def split_by_catalog(text, catalog):
#     """根据目录关键字分区"""
#     sections = []
#     indices = []
#     for title in catalog:
#         idx = text.find(title)
#         if idx != -1:
#             indices.append((idx, title))
#     indices.sort()
#     for i in range(len(indices)):
#         start_idx, title = indices[i]
#         end_idx = indices[i+1][0] if i+1 < len(indices) else len(text)
#         section_text = text[start_idx:end_idx].strip()
#         sections.append({"章节": title, "内容": section_text})
#     return sections
#
# def extract_bid_amount(text):
#     """从文本中提取投标总报价"""
#     pattern = r"(?:总报价|投标报价)[^\d]*(\d{1,3}(?:,\d{3})*(?:\.\d+)?)"
#     match = re.search(pattern, text)
#     if match:
#         return float(match.group(1).replace(",", ""))
#     return None
#
# def check_with_llm(requirement_text, bid_text):
#     """使用大语言模型检查投标文件条款"""
#     prompt = f"""
# 你是一名招标文件审核专家。
# 请判断以下投标文件内容是否满足招标条款要求：
# 条款要求: {requirement_text}
# 投标文件内容: {bid_text}
#
# 请只返回以下格式：
# ✅ 符合要求
# ❌ 不符合要求，并简述理由
# 只输出结果，不要其他解释。
# """
#     try:
#         response = client.chat.completions.create(
#             model="deepseek-chat",
#             messages=[
#                 {"role": "system", "content": "你是一名资深招标文件审核员"},
#                 {"role": "user", "content": prompt}
#             ],
#             max_tokens=300,
#             timeout=30
#         )
#         result_text = response.choices[0].message.content.strip()
#         return result_text
#     except Exception as e:
#         return f"❌ 检查失败: {e}"
#
# # -------------------- 主检查函数 --------------------
# def check_bid(docx_path, catalog):
#     print(f"检查投标文件: {docx_path}")
#     bid_text = read_docx(docx_path)
#     sections = split_by_catalog(bid_text, catalog)
#     print(f"分区完成，数量: {len(sections)}")
#     results = []
#
#     for req in BID_REQUIREMENTS:
#         条款号 = req.get("条款号", "-")
#         要求 = req.get("要求", "")
#         数值限制 = req.get("数值限制", None)
#
#         # 数值条款直接比较
#         if 数值限制 is not None:
#             bid_amount = extract_bid_amount(bid_text)
#             if bid_amount is None:
#                 status = "❌ 未找到投标总报价"
#             elif bid_amount > 数值限制:
#                 status = f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}"
#             else:
#                 status = f"✅ 投标报价 {bid_amount} 符合要求"
#         else:
#             # 调用 LLM 检查整个投标文件
#             status = check_with_llm(要求, bid_text)
#
#         results.append({
#             "条款号": 条款号,
#             "要求": 要求,
#             "结果": status
#         })
#
#     return results
#
# # -------------------- 运行示例 --------------------
# if __name__ == "__main__":
#     # 假设目录从知识库提取
#     catalog = [
#         "1、投标承诺书","2、设计费用清单","3、法定代表人身份证明书",
#         "4、法定代表人授权委托书","5、联合体协议书","6、联合体主办方证明书",
#         "7、投标人概况","8、投标人近年财务状况表","9、投标人类似业绩表",
#         "10、投标人近年发生的诉讼及仲裁情况","11、项目负责人",
#         "12、主要专业设计负责人","13、其他人员汇总表",
#         "14、设计质量、进度、后期服务保证措施","15、其他相关资料"
#     ]
#
#     file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
#     results = check_bid(file_path, catalog)
#
#     # 输出不符合要求的条款
#     for r in results:
#         print("条款:", r["条款号"])
#         print("要求:", r["要求"])
#         print("结果:", r["结果"])
#         print("-"*50)


from docx import Document
import re
from openai import OpenAI
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import hashlib

# -------------------- 配置大语言模型 --------------------
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)

# -------------------- 招标条款 --------------------
BID_REQUIREMENTS = [
    {"条款号":"3.1.1（1）", "要求":"投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号":"3.1.1（2）", "要求":"设计费用清单必须按招标文件规定格式完整提供。"},
    {"条款号":"3.1.1（3）", "要求":"法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
    {"条款号":"3.1.1（4）", "要求":"法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号":"3.1.1（7）", "要求":"投标人概况必须按招标文件规定格式完整提供。"},
    {"条款号":"3.1.1（8）", "要求":"投标人近年财务状况表必须提供。"},
    {"条款号":"3.1.1（9）", "要求":"投标人类似业绩必须按招标文件规定格式完整提供。", "格式检查": ["项目名称", "合同金额", "完成时间"]},
    {"条款号":"3.1.1（10）", "要求":"投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
    {"条款号":"3.1.1（11）", "要求":"项目负责人必须按招标文件规定格式完整提供。"},
    {"条款号":"3.1.1（13）", "要求":"其他人员汇总表必须按招标文件规定格式完整提供。"},
    {"条款号":"3.1.1（14）", "要求":"设计质量、进度、后期服务保证措施必须提供。"},
    {"条款号":"3.1.1（15）", "要求":"投标人必须按规定格式提供《投标人没有被限制或取消投标资格的承诺函》，并加盖电子印章。"},
    {"条款号":"3.1.1（16）", "要求":"设计方案必须提供。"},
    {"条款号":"3.2.4", "要求":"投标报价不得高于最高投标限价3500000.00元。", "数值限制": 3500000.00},
    {"条款号":"3.4.2", "要求":"投标人缴纳的投标保证金满足招标文件规定。"},
    {"条款号":"-", "要求":"设计服务期限必须满足招标文件要求。"},
    {"条款号":"-", "要求":"投标人无违反《禁止投标人串标、弄虚作假投标特别条款》的行为。"}
]

# -------------------- 工具函数 --------------------
def read_docx(file_path):
    """读取 Word 文件，返回全文本"""
    doc = Document(file_path)
    full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
    return "\n".join(full_text)

# def split_by_catalog(text, catalog):
#     """根据目录标题进行分区"""
#     sections = {}
#     for i, title in enumerate(catalog):
#         # 增加模糊匹配，忽略多余空格和标点
#         pattern = re.escape(title).replace(r'\ ', r'\s*')
#         match = list(re.finditer(pattern, text, re.IGNORECASE))
#         if match:
#             start = match[0].start()
#             # 确保 i+1 不越界
#             if i + 1 < len(catalog):
#                 next_pattern = re.escape(catalog[i+1]).replace(r'\ ', r'\s*')
#                 next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
#                 end = next_match[0].start() if next_match else len(text)
#             else:
#                 end = len(text)
#             sections[title] = text[start:end].strip()
#             print(f"检测到章节: {title}, 内容长度: {len(text[start:end])}")
#         else:
#             print(f"未检测到章节: {title}")
#     return sections



def split_by_catalog(text, catalog):
    """根据目录标题进行分区，增强匹配和调试"""
    sections = {}
    for i, title in enumerate(catalog):
        # 增加更灵活的匹配，允许部分字符差异
        pattern = re.escape(title).replace(r'\ ', r'\s*')  # 忽略空格
        pattern = f"(?:{pattern}\\s*[:-]?)?"  # 允许标题后跟冒号或短横线
        match = list(re.finditer(pattern, text, re.IGNORECASE))
        if match:
            start = match[0].start()
            if i + 1 < len(catalog):
                next_pattern = re.escape(catalog[i+1]).replace(r'\ ', r'\s*')
                next_pattern = f"(?:{next_pattern}\\s*[:-]?)?"
                next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
                end = next_match[0].start() if next_match else len(text)
            else:
                end = len(text)
            section_content = text[start:end].strip()
            sections[title] = section_content
            print(f"检测到章节: {title}, 起始位置: {start}, 结束位置: {end}, 内容长度: {len(section_content)}, 内容预览: {section_content[:200]}...")
        else:
            print(f"未检测到章节: {title}, 可能标题未匹配: {pattern}")
    if not sections:
        print("警告: 未能检测到任何章节，检查目录标题是否与文件一致")
    return sections



def extract_bid_amount(text):
    """从文本中提取投标总报价"""
    pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
    match = re.search(pattern, text)
    return float(match.group(1).replace(",", "")) if match else None

def check_with_llm1(requirement_text, full_text, format_check=None):
    """使用大语言模型检查条款"""
    prompt = f"""
你是一名招标文件审核专家。
请判断以下投标文件内容是否满足招标条款要求：
条款要求: {requirement_text}
投标文件全文: {full_text}

"""
    if format_check:
        prompt += f"请特别检查是否包含以下关键字段: {', '.join(format_check)}，格式是否完整。\n"
    prompt += """
请输出格式:
✅ 符合要求
❌ 不符合要求，并简述理由
只输出结果，不要其他解释。
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名资深招标文件审核员"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            timeout=30
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ 检查失败: {e}"



def check_with_llm(requirement_text, full_text, format_check=None):
    """使用大语言模型检查条款"""
    prompt = f"""
你是一名招标文件审核专家。
请判断以下投标文件内容是否满足招标条款要求：
条款要求: {requirement_text}
投标文件全文: {full_text}

"""
    if format_check:
        prompt += f"请特别检查是否包含以下关键字段: {', '.join(format_check)}，字段必须明确标注（例如 '完成时间: XXX'），格式需完整。如果不符合要求，请详细说明原因。\n"
    prompt += """
请输出格式:
✅ 符合要求
❌ 不符合要求，并详细说明理由
只输出结果，不要其他解释。
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名资深招标文件审核员"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,  # 增加 token 限制以容纳详细理由
            timeout=30
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ 检查失败: {e}"


# -------------------- 主检查函数 --------------------
def check_bid(file_path, catalog):
    print(f"检查投标文件: {file_path}")
    text = read_docx(file_path)
    sections = split_by_catalog(text, catalog)
    print("sections===", sections)
    full_text = "\n".join(sections.values())
    results = []

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        格式检查 = req.get("格式检查", None)

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(full_text)
            status = "❌ 未找到投标总报价" if bid_amount is None else \
                     f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}" if bid_amount > 数值限制 else \
                     "✅ 符合要求"
        else:
            status = check_with_llm(要求, full_text, 格式检查)

        if status.startswith("❌"):
            results.append({
                "条款号": 条款号,
                "要求": 要求,
                "结果": status
            })

    return results

def iter_block_items(parent):
    """
    迭代 Word 文档中的段落和表格
    """
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


# def read_docx(file_path):
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8")).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#         elif isinstance(block, Table):
#             for row in block.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(
#                         p.text.strip() for p in cell.paragraphs if p.text.strip()
#                     )
#                     if cell_text:
#                         row_text.append(cell_text)
#                 if row_text:
#                     row_str = "\t".join(row_text)
#                     row_hash = hashlib.md5(row_str.encode("utf-8")).hexdigest()
#                     if row_hash not in seen_hashes:
#                         seen_hashes.add(row_hash)
#                         full_text.append(row_str)
#
#     return "\n".join(full_text)


def read_docx(file_path):
    doc = Document(file_path)
    full_text = []
    seen_hashes = set()

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para_text = block.text.strip()
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)
                    print(f"Paragraph: {para_text}")  # 调试输出
        elif isinstance(block, Table):
            for row in block.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    row_str = "\t".join(row_text)
                    row_hash = hashlib.md5(row_str.encode("utf-8")).hexdigest()
                    if row_hash not in seen_hashes:
                        seen_hashes.add(row_hash)
                        full_text.append(row_str)
                        print(f"Table Row: {row_str}")  # 调试输出
    return "\n".join(full_text)


# -------------------- 运行示例 --------------------
if __name__ == "__main__":
    catalog = [
        "1、投标承诺书","2、设计费用清单","3、法定代表人身份证明书",
        "4、法定代表人授权委托书","5、联合体协议书","6、联合体主办方证明书",
        "7、投标人概况","8、投标人近年财务状况表","9、投标人类似业绩表",
        "10、投标人近年发生的诉讼及仲裁情况","11、项目负责人",
        "12、主要专业设计负责人","13、其他人员汇总表",
        "14、设计质量、进度、后期服务保证措施","15、其他相关资料"
    ]

    file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
    # file_path = "F:\\Ubuntu\\招标\\zhao\\zhaobiao\\商务标\\测试.docx"
    text = read_docx(file_path)
    print(text)
    sections = split_by_catalog(text, catalog)
    print('sections-------', sections)
    results = check_bid(file_path, catalog)

    # 只输出不符合要求的条款
    for r in results:
        print("条款:", r["条款号"])
        print("要求:", r["要求"])
        print("结果:", r["结果"])
        print("-"*50)
