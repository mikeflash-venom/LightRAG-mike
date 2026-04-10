# import re
# import subprocess
# from openai import OpenAI
# from docx import Document
# from docx.oxml.table import CT_Tbl
# from docx.oxml.text.paragraph import CT_P
# from docx.table import Table
# from docx.text.paragraph import Paragraph
# import hashlib
#
# # -------------------- 配置大语言模型 --------------------
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# # -------------------- 招标条款 --------------------
# BID_REQUIREMENTS = [
#     {"条款号": "3.1.1（1）",
#      "要求": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号": "3.1.1（2）", "要求": "设计费用清单必须按招标文件规定格式完整提供。"},
#     {"条款号": "3.1.1（3）", "要求": "法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
#     {"条款号": "3.1.1（4）",
#      "要求": "法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
#     {"条款号": "3.1.1（7）", "要求": "投标人概况必须按招标文件规定格式完整提供。"},
#     {"条款号": "3.1.1（8）", "要求": "投标人近年财务状况表必须提供。"},
#     {"条款号": "3.1.1（9）", "要求": "投标人类似业绩必须按招标文件需要提供。"},
#     {"条款号": "3.1.1（10）", "要求": "投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
#     {"条款号": "3.1.1（11）", "要求": "项目负责人必须按招标文件规定格式完整提供。"},
#     {"条款号": "3.1.1（13）", "要求": "要有其他人员汇总表。"},
#     {"条款号": "3.1.1（14）", "要求": "设计质量、进度、后期服务保证措施必须提供。"},
#     {"条款号": "3.1.1（15）", "要求": "必须提供《投标人没有被限制或取消投标资格的承诺函》。"},
#     {"条款号": "3.1.1（16）", "要求": "设计方案必须提供。"},
#     {"条款号": "3.2.4", "要求": "投标报价不得高于最高投标限价3500000.00元。", "数值限制": 3500000.00},
#     {"条款号": "3.4.2", "要求": "投标人缴纳的投标保证金满足招标文件规定。"},
#     {"条款号": "-", "要求": "设计服务期限必须满足招标文件要求。"},
#     {"条款号": "-", "要求": "投标人无违反《禁止投标人串标、弄虚作假投标特别条款》的行为。"}
# ]
#
#
# # -------------------- 从知识库动态获取目录 --------------------
# def get_catalog_from_knowledge_base():
#     """通过子进程调用 lightrag_api_zhaobiao.py 获取目录"""
#     query = "投标文件格式的目录所有内容是什么？"
#     try:
#         result = subprocess.run(
#             ["python", "./zhaobiao2/test/lightrag_api_zhaobiao.py", "--query", query],
#             capture_output=True,
#             text=True,
#             encoding="gbk",
#             errors="ignore"
#         )
#         print("result------", result)
#     except Exception as e:
#         raise ValueError(f"子进程调用失败: {e}")
#
#     response = result.stdout
#     if not response:
#         raise ValueError("知识库查询返回空输出，请检查 lightrag_api_zhaobiao.py 或环境配置")
#
#     print("response===========", response)
#     pattern = r'1\.\s*\*\*投标承诺书\*\*.*?\n\s*15\.\s*\*\*其他相关资料\*\*'
#     match = re.search(pattern, response, re.DOTALL | re.MULTILINE)
#     print("match===========", match)
#
#     if match:
#         catalog_text = match.group(0)
#         catalog = [line.strip() for line in catalog_text.split('\n') if
#                    line.strip() and re.match(r'^\d+\.\s*\*\*.*\*\*$', line)]
#         print("catalog===========", catalog)
#         if not catalog:
#             raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")
#         return catalog
#     else:
#         raise ValueError("无法从知识库查询结果中提取目录内容")
#
#
# # -------------------- 工具函数 --------------------
# def read_docx(file_path):
#     """读取 Word 文件，返回全文本"""
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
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
#                     row_hash = hashlib.md5(row_str.encode("utf-8", errors="ignore")).hexdigest()
#                     if row_hash not in seen_hashes:
#                         seen_hashes.add(row_hash)
#                         full_text.append(row_str)
#
#     return "\n".join(full_text)
#
#
# def split_by_catalog(text, catalog):
#     """根据目录标题进行分区，适配 Markdown 格式的标题"""
#     sections = {}
#     for i, title in enumerate(catalog):
#         clean_title = re.sub(r'\*\*(.*?)\*\*', r'\1', title)
#         pattern = re.escape(clean_title).replace(r'\ ', r'\s*')
#         match = list(re.finditer(pattern, text, re.IGNORECASE))
#         if match:
#             start = match[0].start()
#             if i + 1 < len(catalog):
#                 next_clean_title = re.sub(r'\*\*(.*?)\*\*', r'\1', catalog[i + 1])
#                 next_pattern = re.escape(next_clean_title).replace(r'\ ', r'\s*')
#                 next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
#                 end = next_match[0].start() if next_match else len(text)
#             else:
#                 end = len(text)
#             sections[clean_title] = text[start:end].strip()
#             print(f"检测到章节: {clean_title}, 内容长度: {len(text[start:end])}")
#         else:
#             print(f"未检测到章节: {clean_title}")
#     return sections
#
#
# def extract_bid_amount(text):
#     """从文本中提取投标总报价"""
#     pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
#     match = re.search(pattern, text)
#     return float(match.group(1).replace(",", "")) if match else None
#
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
#
#
# # -------------------- 主检查函数 --------------------
# def check_bid(file_path):
#     print(f"检查投标文件: {file_path}")
#     catalog = get_catalog_from_knowledge_base()
#     text = read_docx(file_path)
#     print("docx_text===========", text[:500])
#     sections = split_by_catalog(text, catalog)
#     # print("sections===", sections)
#     full_text = "\n".join(sections.values())
#     results = []
#
#     for req in BID_REQUIREMENTS:
#         条款号 = req.get("条款号", "-")
#         要求 = req.get("要求", "")
#         数值限制 = req.get("数值限制", None)
#         格式检查 = req.get("格式检查", None)
#
#         if 数值限制 is not None:
#             bid_amount = extract_bid_amount(full_text)
#             status = "❌ 未找到投标总报价" if bid_amount is None else \
#                 f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}" if bid_amount > 数值限制 else \
#                     "✅ 符合要求"
#         else:
#             status = check_with_llm(要求, full_text, 格式检查)
#
#         if status.startswith("❌"):
#             results.append({
#                 "条款号": 条款号,
#                 "要求": 要求,
#                 "结果": status
#             })
#
#     return results
#
#
# def iter_block_items(parent):
#     """迭代 Word 文档中的段落和表格"""
#     parent_elm = parent.element.body
#     for child in parent_elm.iterchildren():
#         if isinstance(child, CT_P):
#             yield Paragraph(child, parent)
#         elif isinstance(child, CT_Tbl):
#             yield Table(child, parent)
#
#
# # -------------------- 运行示例 --------------------
# if __name__ == "__main__":
#     file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
#     results = check_bid(file_path)
#
#     # 只输出不符合要求的条款
#     for r in results:
#         print("条款:", r["条款号"])
#         print("要求:", r["要求"])
#         print("结果:", r["结果"])
#         print("-" * 50)


import re
import subprocess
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
    {"条款号": "3.1.1（1）",
     "要求": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号": "3.1.1（2）", "要求": "设计费用清单必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（3）", "要求": "法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
    {"条款号": "3.1.1（4）",
     "要求": "法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号": "3.1.1（7）", "要求": "投标人概况必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（8）", "要求": "投标人近年财务状况表必须提供。"},
    {"条款号": "3.1.1（9）", "要求": "投标人类似业绩必须按招标文件需要提供。"},
    {"条款号": "3.1.1（10）", "要求": "投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（11）", "要求": "项目负责人必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（13）", "要求": "要有其他人员汇总表。"},
    {"条款号": "3.1.1（14）", "要求": "设计质量、进度、后期服务保证措施必须提供。"},
    {"条款号": "3.1.1（15）", "要求": "必须提供《投标人没有被限制或取消投标资格的承诺函》。"},
    {"条款号": "3.1.1（16）", "要求": "设计方案必须提供。"},
    {"条款号": "3.2.4", "要求": "投标报价不得高于最高投标限价3500000.00元。", "数值限制": 3500000.00},
    {"条款号": "3.4.2", "要求": "投标人缴纳的投标保证金满足招标文件规定。"},
    {"条款号": "-", "要求": "设计服务期限必须满足招标文件要求。"},
    {"条款号": "-", "要求": "投标人无违反《禁止投标人串标、弄虚作假投标特别条款》的行为。"}
]


# -------------------- 从知识库动态获取目录 --------------------
def get_catalog_from_knowledge_base():
    """通过子进程调用 lightrag_api_zhaobiao.py 获取目录"""
    query = "投标文件格式的目录所有内容是什么？"
    try:
        result = subprocess.run(
            ["python", "./zhaobiao2/test/lightrag_api_zhaobiao.py", "--query", query],
            capture_output=True,
            text=True,
            encoding="gbk",
            errors="ignore"
        )
        print("result------", result)
    except Exception as e:
        raise ValueError(f"子进程调用失败: {e}")

    response = result.stdout
    if not response:
        raise ValueError("知识库查询返回空输出，请检查 lightrag_api_zhaobiao.py 或环境配置")

    print("response===========", response)

    # 提取所有以数字和点开头的目录项，适配带或不带 ** 的格式
    catalog_lines = [line.strip() for line in response.splitlines()
                     if line.strip() and re.match(r'^\d+\.\s*\S+', line)]

    print("catalog_lines===========", catalog_lines)
    if not catalog_lines or len(catalog_lines) < 2:
        raise ValueError(f"无法提取有效的目录项，提取到的行: {catalog_lines}")

    # 检测是否包含 **，统一格式
    has_markdown = any('**' in line for line in catalog_lines)
    print('has_markdown======', has_markdown)
    if not has_markdown:
        # 如果不带 **，添加 ** 以统一格式
        catalog_lines = [re.sub(r'^\d+\.\s*(.+)$', r'\g<0> **\1**', line) for line in catalog_lines]

    # 获取第一个和最后一个目录项
    first_item = catalog_lines[0]
    last_item = catalog_lines[-1]

    # 提取纯文本标题（去掉编号和可能的 **）
    first_title = re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', first_item)
    last_title = re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', last_item)

    # 动态构造正则表达式
    pattern = rf'{re.escape(first_item)}.*?\n\s*{re.escape(last_item)}'
    match = re.search(pattern, response, re.DOTALL | re.MULTILINE)
    print("match===========", match)

    if match:
        catalog_text = match.group(0)
        catalog = catalog_lines
        print("catalog===========", catalog)
        if not catalog:
            raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")
        return catalog
    else:
        raise ValueError(f"无法从知识库查询结果中提取目录内容，first_item={first_item}, last_item={last_item}")


# -------------------- 工具函数 --------------------
def read_docx(file_path):
    """读取 Word 文件，返回全文本"""
    doc = Document(file_path)
    full_text = []
    seen_hashes = set()

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para_text = block.text.strip()
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)
        elif isinstance(block, Table):
            for row in block.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = " ".join(
                        p.text.strip() for p in cell.paragraphs if p.text.strip()
                    )
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    row_str = "\t".join(row_text)
                    row_hash = hashlib.md5(row_str.encode("utf-8", errors="ignore")).hexdigest()
                    if row_hash not in seen_hashes:
                        seen_hashes.add(row_hash)
                        full_text.append(row_str)

    return "\n".join(full_text)


def split_by_catalog(text, catalog):
    """根据目录标题进行分区，适配带或不带 Markdown 格式的标题"""
    sections = {}
    for i, title in enumerate(catalog):
        # 移除编号和可能的 **，处理括号备注
        clean_title = re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', title)
        pattern = re.escape(clean_title).replace(r'\ ', r'\s*')
        match = list(re.finditer(pattern, text, re.IGNORECASE))
        if match:
            start = match[0].start()
            if i + 1 < len(catalog):
                next_clean_title = re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', catalog[i + 1])
                next_pattern = re.escape(next_clean_title).replace(r'\ ', r'\s*')
                next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
                end = next_match[0].start() if next_match else len(text)
            else:
                end = len(text)
            sections[clean_title] = text[start:end].strip()
            print(f"检测到章节: {clean_title}, 内容长度: {len(text[start:end])}")
        else:
            print(f"未检测到章节: {clean_title}")
    return sections


def extract_bid_amount(text):
    """从文本中提取投标总报价"""
    pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
    match = re.search(pattern, text)
    return float(match.group(1).replace(",", "")) if match else None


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
            max_tokens=500,
            timeout=30
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ 检查失败: {e}"


# -------------------- 主检查函数 --------------------
def check_bid(file_path):
    print(f"检查投标文件: {file_path}")
    catalog = get_catalog_from_knowledge_base()
    text = read_docx(file_path)
    print("docx_text===========", text[:500])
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
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


# -------------------- 运行示例 --------------------
if __name__ == "__main__":
    file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
    results = check_bid(file_path)

    # 只输出不符合要求的条款
    for r in results:
        print("条款:", r["条款号"])
        print("要求:", r["要求"])
        print("结果:", r["结果"])
        print("-" * 50)
