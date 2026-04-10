import re
import subprocess
from openai import OpenAI
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import hashlib
from difflib import SequenceMatcher
import json
# from ..zhaobiao2.test.lightrag_api_zhaobiao1 import rag, QueryParam
from zhaobiao2.test.lightrag_api_zhaobiao1 import rag, QueryParam

# -------------------- 配置大语言模型 --------------------
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)

# -------------------- 招标条款 --------------------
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


def markdown_json_to_list(md_text: str):
    # 提取第一个 ```json ... ``` 之间的内容
    match = re.search(r"```json\s*(.*?)\s*```", md_text, re.DOTALL)
    if not match:
        raise ValueError("未找到 JSON 代码块，原始内容：\n" + md_text[:500])

    json_str = match.group(1).strip()

    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print("解析失败，内容如下：")
        print(json_str)
        raise



# def get_catalog_from_knowledge_tiaokuan():
#     """
#     直接调用 LightRAG 的 query 获取投标文件初步评审标准。
#     返回 rag.query() 的结果（字符串）。
#     """
#     query = (
#         "评标办法中，投标文件初步评审标准所有内容是什么？"
#         "请原样输出完整的表格或清单，不要省略或改写。"
#         "必须包含最高投标限价。"
#     )
#
#     # 直接调用 LightRAG
#     response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
#     print('response**********************', response)
#     res = markdown_json_to_list(response)
#     cleaned_res = []
#     for item in res:
#         if isinstance(item, dict):
#             # 去掉要求字段里可能的换行符
#             item['要求'] = item['要求'].replace('\n', '').strip()
#             cleaned_res.append(item)
#         else:
#             print("⚠️ 警告：列表中存在非字典元素，已忽略：", item)
#     print('res**********************', cleaned_res)
#     return cleaned_res


def get_catalog_from_knowledge_tiaokuan():
    query = (
        "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
        "请返回完整的表格或清单，不要省略或改写。"
        "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
        "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
        "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
    )
    # query = (
    #     "请从《评标办法》中提取【投标文件初步评审标准】。"
    #     "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
    #     "但是，如果评标办法或相关条款中提到最高投标限价，请务必提取，并在输出 JSON 中增加字段 '数值限制'（必须为数字）。"
    #     "输出格式为 JSON 数组，每个元素包含：条款号、要求，如有金额限制则增加字段 '数值限制'（数值类型）。"
    # )

    response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
    print("response**********************", response)

    try:
        res = markdown_json_to_list(response)
    except Exception:
        print("⚠️ 没有 JSON 格式，尝试按行解析")
        res = []
        for line in response.splitlines():
            if line.strip():
                res.append({"要求": line.strip()})

    cleaned_res = []
    for item in res:
        if isinstance(item, dict):
            要求 = item.get("要求", "").replace("\n", "").strip()

            # 🔍 统一检查最高投标限价的数值
            match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
            if match:
                item["数值限制"] = float(match.group(1).replace(",", ""))
            elif str(item.get("数值限制", "")).isdigit():
                # 如果本身就是数字字符串，也转 float
                item["数值限制"] = float(item["数值限制"])
            else:
                # 没找到，就保持原样（可能是“最高投标限价”文字）
                pass

            cleaned_res.append(item)

    print("res**********************", cleaned_res)
    return cleaned_res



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

    # 提取纯文本标题（去掉编号、** 和括号备注）
    catalog = [re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', line)
               for line in catalog_lines]

    print("catalog===========", catalog)
    if not catalog:
        raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")

    return catalog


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

    # 调试输出所有段落和表格内容
    print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
    print("all_tables===========", [row for table in doc.tables for row in table.rows][:10])
    return "\n".join(full_text)


def split_by_catalog1(text, catalog):
    """根据目录标题进行分区，支持模糊匹配，返回未检测和空章节"""
    sections = {}
    missing_sections = []
    empty_sections = []
    # 提取文档中的所有潜在标题行
    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]
    print("potential_titles===========", potential_titles[:50])

    for i, title in enumerate(catalog):
        # 清理标题，移除编号、**、括号和常见符号
        clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()

        # 优先尝试精确匹配
        pattern = rf'(?:(?:\d+[.\、]|\b)\s*{re.escape(clean_title)}\s*(?:[：:]|\b))'
        match = list(re.finditer(pattern, text, re.IGNORECASE))

        if match:
            start = match[0].start()
            if i + 1 < len(catalog):
                next_clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', catalog[i + 1]).strip()
                next_clean_title = re.sub(r'\s+', ' ', next_clean_title).strip()
                next_pattern = rf'(?:(?:\d+[.\、]|\b)\s*{re.escape(next_clean_title)}\s*(?:[：:]|\b))'
                next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
                end = next_match[0].start() if next_match else len(text)
            else:
                end = len(text)
            section_content = text[start:end].strip()
            sections[clean_title] = section_content
            print(f"检测到章节: {clean_title}, 内容长度: {len(section_content)}")
            if not section_content.strip():
                empty_sections.append(clean_title)
        else:
            # 尝试模糊匹配
            best_match = None
            best_ratio = 0
            best_title = None
            for potential in potential_titles:
                clean_potential = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', potential).strip()
                clean_potential = re.sub(r'\s+', ' ', clean_potential).strip()
                ratio = SequenceMatcher(None, clean_title, clean_potential).ratio()
                if ratio > best_ratio and ratio > 0.6:  # 降低阈值到0.6
                    best_ratio = ratio
                    best_match = potential
                    best_title = clean_title

            if best_match:
                clean_best_match = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', best_match).strip()
                clean_best_match = re.sub(r'\s+', ' ', clean_best_match).strip()
                # pattern = rf'(?:(?:\d+[.\、]|\b)\s*{re.escape(clean_best_match)}\s*(?:[：:]|\b))'
                # pattern = rf'{re.escape(clean_title)}'
                pattern = rf'{re.escape(clean_title[:8])}'  # 只匹配前8个字
                match = list(re.finditer(pattern, text, re.IGNORECASE))
                if match:
                    start = match[0].start()
                    if i + 1 < len(catalog):
                        next_clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', catalog[i + 1]).strip()
                        next_clean_title = re.sub(r'\s+', ' ', next_clean_title).strip()
                        next_pattern = rf'(?:(?:\d+[.\、]|\b)\s*{re.escape(next_clean_title)}\s*(?:[：:]|\b))'
                        next_match = list(re.finditer(next_pattern, text, re.IGNORECASE))
                        end = next_match[0].start() if next_match else len(text)
                    else:
                        end = len(text)
                    section_content = text[start:end].strip()
                    sections[clean_title] = section_content
                    print(
                        f"模糊匹配章节: {clean_title} -> {best_match} (相似度: {best_ratio:.2f}), 内容长度: {len(section_content)}")
                    if not section_content.strip():
                        empty_sections.append(clean_title)
                else:
                    missing_sections.append(clean_title)
                    print(
                        f"未检测到章节: {clean_title}, 模糊匹配失败，最佳候选: {best_match} (相似度: {best_ratio:.2f})")
            else:
                missing_sections.append(clean_title)
                print(f"未检测到章节: {clean_title}, 无模糊匹配候选")
    print("missing_sections_before_return===========", missing_sections)  # 添加调试输出
    return sections, missing_sections, empty_sections

from difflib import SequenceMatcher

def is_similar(a, b, threshold=0.7):
    """模糊相似度判断"""
    return SequenceMatcher(None, a, b).ratio() >= threshold

def normalize_title(title):
    """清理标题，去掉容易波动的词"""
    # 可以根据经验增加常见波动词
    return re.sub(r"(表|情况|设计)", "", title)

def split_by_catalog(text, catalog):
    """根据目录标题进行分区，支持模糊匹配，返回未检测和空章节"""
    sections = {}
    missing_sections = []
    empty_sections = []

    # 提取文档中的所有潜在标题行
    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]
    print("potential_titles===========", potential_titles[:50])

    for i, title in enumerate(catalog):
        # 目录里的标题清理
        clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()

        found_title = None

        # 遍历正文中的候选标题
        for potential in potential_titles:
            clean_potential = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', potential).strip()
            clean_potential = re.sub(r'\s+', ' ', clean_potential).strip()

            # 1. 精确匹配
            if clean_title == clean_potential:
                found_title = potential
                break
            # 2. 模糊匹配（相似度 > 0.7）
            elif is_similar(clean_title, clean_potential, 0.7):
                found_title = potential
                break
            # 3. 关键词包含匹配（去掉修饰词后再比较）
            elif normalize_title(clean_title) == normalize_title(clean_potential):
                found_title = potential
                break

        if found_title:
            start = text.find(found_title)
            if i + 1 < len(catalog):
                next_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', catalog[i + 1]).strip()
                next_title = re.sub(r'\s+', ' ', next_title).strip()
                next_pos = text.find(next_title, start + 1)
                end = next_pos if next_pos != -1 else len(text)
            else:
                end = len(text)

            section_content = text[start:end].strip()
            sections[clean_title] = section_content
            print(f"匹配成功: {clean_title} -> {found_title}, 内容长度: {len(section_content)}")

            if not section_content.strip():
                empty_sections.append(clean_title)
        else:
            missing_sections.append(clean_title)
            print(f"未检测到章节: {clean_title}")

    return sections, missing_sections, empty_sections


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
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    # print("sections===", sections)
    print("missing_sections===", missing_sections)
    print("empty_sections===", empty_sections)
    full_text = "\n".join(sections.values())
    results = []

    BID_REQUIREMENTS = get_catalog_from_knowledge_tiaokuan()


    # # 检查招标条款
    # for req in BID_REQUIREMENTS:
    #     条款号 = req.get("条款号", "-")
    #     要求 = req.get("要求", "")
    #     数值限制 = req.get("数值限制", None)
    #     格式检查 = req.get("格式检查", None)
    #
    #     # if 数值限制 is not None:
    #     #     bid_amount = extract_bid_amount(full_text)
    #     #     print('bid_amount======', bid_amount)
    #     #     status = "❌ 未找到投标总报价" if bid_amount is None else \
    #     #         f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}" if bid_amount > 数值限制 else \
    #     #             "✅ 符合要求"
    #     if 数值限制 is not None:
    #         bid_amount = extract_bid_amount(full_text)
    #         数值限制_float = float(数值限制)  # ⚡ 确保是 float
    #         print('数值限制_float---------', 数值限制_float)
    #         status = "❌ 未找到投标总报价" if bid_amount is None else \
    #             f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}" if bid_amount > 数值限制_float else \
    #                 "✅ 符合要求"
    #     else:
    #         status = check_with_llm(要求, full_text, 格式检查)
    #
    #     if status.startswith("❌"):
    #         results.append({
    #             "条款号": 条款号,
    #             "要求": 要求,
    #             "结果": status
    #         })
    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        格式检查 = req.get("格式检查", None)

        status = None  # 先置空

        # 1. 如果是金额限制，严格检查
        if 数值限制 is not None:
            bid_amount = extract_bid_amount(full_text)
            数值限制_float = float(数值限制)
            print('数值限制_float---------', 数值限制_float)
            status = "❌ 未找到投标总报价" if bid_amount is None else \
                     f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}" if bid_amount > 数值限制_float else \
                     "✅ 符合要求"

        # # 2. 如果要求里有“表”或“附表”，只要文档里找到关键词就算通过
        # elif "表" in 要求 or "附表" in 要求:
        #     keyword = re.sub(r"必须.*", "", 要求).strip()  # 去掉“必须按xxx提供”只留核心词
        #     keyword = keyword.replace("：", "").replace(":", "")
        #     if any(keyword in section for section in sections.values()):
        #         status = "✅ 找到相关表格，符合要求"
        #     else:
        #         status = f"❌ 未找到要求的表格: {keyword}"
        elif "表" in 要求 or "附表" in 要求:
            keyword = re.sub(r"必须.*", "", 要求).strip()
            keyword = keyword.replace("：", "").replace(":", "")
            if any(keyword in section for section in sections.values()):
                # 如果条款里还包含额外要求（印章、签字等），用 LLM 再做进一步验证
                if "印章" in 要求 or "签字" in 要求 or "签章" in 要求:
                    status = check_with_llm(要求, full_text)
                else:
                    status = "✅ 找到相关表格，符合要求"
            else:
                status = f"❌ 未找到要求的表格: {keyword}"

        # 3. 其他情况用 LLM 判断
        else:
            status = check_with_llm(要求, full_text, 格式检查)

        if status.startswith("❌"):
            results.append({
                "条款号": 条款号,
                "要求": 要求,
                "结果": status
            })


    # 添加缺失目录项提示
    for missing in missing_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件必须包含目录项: {missing}",
            "结果": f"❌ 缺少目录项: {missing}"
        })

    # 添加空章节提示
    for empty in empty_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件目录项 {empty} 必须包含有效内容",
            "结果": f"❌ 章节内容为空: {empty}"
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
