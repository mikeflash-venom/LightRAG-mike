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
from zhaobiao2.test.lightrag_api_zhaobiao2 import rag as my_rag, QueryParam as MyQueryParam
from zhaobiao2.test.lightrag_api_zhaobiao3 import rag as my_rag3, QueryParam as MyQueryParam3


# -------------------- 配置大语言模型 --------------------
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)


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
#     query = (
#         "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
#         "请返回完整的表格或清单，不要省略或改写。"
#         "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
#         "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
#         "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
#     )
#
#     response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
#     print("response**********************", response)
#
#     try:
#         res = markdown_json_to_list(response)
#     except Exception:
#         print("⚠️ 没有 JSON 格式，尝试按行解析")
#         res = []
#         for line in response.splitlines():
#             if line.strip():
#                 res.append({"要求": line.strip()})
#
#     cleaned_res = []
#     for item in res:
#         if isinstance(item, dict):
#             要求 = item.get("要求", "").replace("\n", "").strip()
#
#             # 🔍 统一检查最高投标限价的数值
#             match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
#             if match:
#                 item["数值限制"] = float(match.group(1).replace(",", ""))
#             elif str(item.get("数值限制", "")).isdigit():
#                 # 如果本身就是数字字符串，也转 float
#                 item["数值限制"] = float(item["数值限制"])
#             else:
#                 # 没找到，就保持原样（可能是“最高投标限价”文字）
#                 pass
#
#             cleaned_res.append(item)
#
#     print("res**********************", cleaned_res)
#     return cleaned_res

def get_catalog_from_knowledge_tiaokuan():
    query = (
        "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
        "请返回完整的表格或清单，不要省略或改写。"
        "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
        "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
        "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
    )

    response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
    # print("response**********************", response)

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

            # 🔍 检查是否包含最高投标限价
            match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
            if match:
                item["数值限制"] = float(match.group(1).replace(",", ""))
            elif str(item.get("数值限制", "")).isdigit():
                item["数值限制"] = float(item["数值限制"])
            # 否则保持原样

            cleaned_res.append(item)

    # ⭐ 把商务标的评分项也追加进来
    # shangwu_items = get_catalog_from_knowledge_shangwu()
    # if shangwu_items:
    #     for i, item in enumerate(shangwu_items.splitlines(), start=1):
    #         item = item.strip(" \n0123456789.、")
    #         if item:
    #             cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})

    # shangwu_items = get_catalog_from_knowledge_shangwu()
    # if shangwu_items:
    #     for i, item in enumerate(shangwu_items.splitlines(), start=1):
    #         item = item.strip(" \n0123456789.、")
    #
    #         # 🚫 跳过无关行
    #         if not item:
    #             continue
    #         if any(bad in item for bad in ["References", "商务标详细评审", "评分标准", "附件", "说明"]):
    #             continue
    #
    #         cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})

    # ⭐ 把商务标的评分项也追加进来
    shangwu_items = get_catalog_from_knowledge_shangwu()
    if shangwu_items:
        for i, item in enumerate(shangwu_items, start=1):
            cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})

    jishu_items = get_catalog_from_knowledge_jishu()
    if jishu_items:
        for i, item in enumerate(jishu_items, start=1):
            cleaned_res.append({"条款号": f"技术标-{i}", "要求": item})

    # print("res**********************", cleaned_res)
    return cleaned_res



# def get_catalog_from_knowledge_shangwu():
#     query = (
#         "评标办法的 商务标详细评审标准内容中评分项目有哪些？只需要评分项名称"
#     )
#     # my_rag
#     # MyQueryParam
#     response = my_rag.query(query, param=MyQueryParam(mode="mix", top_k=200))
#     print("response_===============", response)
#     return response

def get_catalog_from_knowledge_shangwu():
    query = (
        "评标办法的 商务标详细评审标准内容中评分项目有哪些？只需要评分项名称"
    )
    response = my_rag.query(query, param=MyQueryParam(mode="mix", top_k=200))
    # print("response************%%%%%%%", response)

    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        # ✅ 只保留以数字序号开头的条目
        if re.match(r"^\d+[\.\、]", line):
            # 去掉前面的序号，只要纯文本
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)
    return cleaned_items


def get_catalog_from_knowledge_jishu():
    query = (
        "评标办法的 技术标详细评审标准内容中评分项目有哪些？？只需要评分项名称"
    )
    # query = (
    #     "评标办法的 评审标准内容中评分项目有哪些？只需要评分项名称和对应的评分标准"
    # )
    response = my_rag3.query(query, param=MyQueryParam3(mode="mix", top_k=200))
    # print("MyQueryParam3=====================", response)

    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        # ✅ 只保留以数字序号开头的条目
        if re.match(r"^\d+[\.\、]", line):
            # 去掉前面的序号，只要纯文本
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)

    return cleaned_items

# def get_catalog_from_knowledge_jishu():
#     query = (
#         "评标办法的 技术标详细评审标准内容中评分项目有哪些？请输出格式："
#         "序号. 评分项名称：评分标准第一句话（去掉后面的分值描述）"
#     )
#     response = my_rag3.query(query, param=MyQueryParam3(mode="mix", top_k=200))
#     print("MyQueryParam3=====================", response)
#     cleaned_items = []
#     for line in response.splitlines():
#         line = line.strip()
#         # ✅ 只保留以数字序号开头的条目
#         if re.match(r"^\d+[\.\、]", line):
#             # 去掉前面的序号，只要纯文本
#             item = re.sub(r"^\d+[\.\、]\s*", "", line)
#             cleaned_items.append(item)
#     print('cleaned_items=================', cleaned_items)
#     return cleaned_items

    # cleaned_items = []
    # in_jishu = False
    #
    # for line in response.splitlines():
    #     line = line.strip()
    #
    #     # 切换到“技术标”部分
    #     if "技术标详细评审标准" in line:
    #         in_jishu = True
    #         continue
    #
    #     if not in_jishu:
    #         continue
    #
    #     # 只保留以数字序号开头的
    #     if re.match(r"^\d+[\.\、]", line):
    #         # 去掉前面的序号和加粗符号
    #         title = re.sub(r"^\d+[\.\、]\s*[*]*", "", line)
    #         title = re.sub(r"[*]*$", "", title).strip()
    #         current_title = title
    #     elif "评分标准" in line and current_title:
    #         # 只取评分标准的第一句话（句号前/分号前）
    #         first_sentence = re.split(r"[；。]", line.replace("评分标准：", "").strip())[0]
    #         cleaned_items.append(f"{current_title}：{first_sentence}")
    #         current_title = None  # 避免重复加
    #
    # print('cleaned_items=================', cleaned_items)
    #
    # return cleaned_items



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
        # print("result------", result)
    except Exception as e:
        raise ValueError(f"子进程调用失败: {e}")

    response = result.stdout
    if not response:
        raise ValueError("知识库查询返回空输出，请检查 lightrag_api_zhaobiao.py 或环境配置")

    # print("response===========", response)

    # 提取所有以数字和点开头的目录项，适配带或不带 ** 的格式
    catalog_lines = [line.strip() for line in response.splitlines()
                     if line.strip() and re.match(r'^\d+\.\s*\S+', line)]

    # print("catalog_lines===========", catalog_lines)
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
    # print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
    # print("all_tables===========", [row for table in doc.tables for row in table.rows][:10])
    return "\n".join(full_text)



def is_effective_content(text):
    """
    判断章节内容是否有效（非空）
    """
    if not text or len(text.strip()) == 0:
        return False

    # 去掉常见无效填充
    cleaned = re.sub(r'\s+', '', text)  # 去掉所有空格和换行
    cleaned = cleaned.replace("无", "").replace("空白", "").replace("见网站", "")

    # 如果去掉这些无效词后没剩下内容，就算空
    if len(cleaned.strip()) == 0:
        return False

    # 判断是不是空表格框架（只有边框符号/占位符）
    if re.fullmatch(r"[\|\-─\+、，。：:.【】\[\]（）()0-9a-zA-Z]*", cleaned):
        return False

    return True

def is_similar(a, b, threshold=0.7):
    """模糊相似度判断"""
    return SequenceMatcher(None, a, b).ratio() >= threshold

def normalize_title(title):
    """清理标题，去掉容易波动的词"""
    # 可以根据经验增加常见波动词
    return re.sub(r"(表|情况|设计)", "", title)


def split_by_catalog(text, catalog):
    sections = {}
    missing_sections = []
    empty_sections = []

    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]

    for i, title in enumerate(catalog):
        clean_title = re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', '', clean_title)
        print('clean_title^^^^^^^^^^^^', clean_title)
        matched_title = None
        matched_content = None
        for line in potential_titles:
            line_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', line))
            if clean_title in line_clean or SequenceMatcher(None, clean_title, line_clean).ratio() >= 0.7:
                matched_title = line
                start = text.find(matched_title)

                # 找下一个章节标题
                if i + 1 < len(catalog):
                    next_title = re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', catalog[i + 1]).strip()
                    next_title = re.sub(r'\s+', '', next_title)
                    next_pos = len(text)
                    for line2 in potential_titles:
                        line2_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', line2))
                        if line2_clean != line_clean and (next_title in line2_clean or SequenceMatcher(None, next_title,
                                                                                                       line2_clean).ratio() >= 0.7):
                            next_pos = text.find(line2, start + 1)
                            break
                else:
                    next_pos = len(text)  # 最后一章直接到文本末尾

                matched_content = text[start:next_pos].strip()
                print('matched_content%%%%%%%%%%%%', matched_content)
                break
        # print('matched_content@@@@@@@@@@@@@@@@@@@', matched_content)

        if matched_content:
            sections[clean_title] = matched_content
            if not is_effective_content(matched_content):
                empty_sections.append(clean_title)
        else:
            missing_sections.append(clean_title)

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
    catalog = get_catalog_from_knowledge_base()
    text = read_docx(file_path)
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    results = []

    BID_REQUIREMENTS = get_catalog_from_knowledge_tiaokuan()

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)

        core_req = re.sub(r"必须.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req)

        matched_content = None
        for sec_title, sec_content in sections.items():
            if core_req in sec_title or SequenceMatcher(None, core_req, sec_title).ratio() >= 0.7:
                matched_content = sec_content
                break

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(text)
            数值限制_float = float(数值限制)
            status = (
                "❌ 未找到投标总报价"
                if bid_amount is None
                else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                if bid_amount > 数值限制_float
                else "✅ 符合要求"
            )
        else:
            if matched_content:
                if is_effective_content(matched_content):
                    # 检查印章/签字
                    if any(x in 要求 for x in ["印章", "签字", "签章"]):
                        if "电子印章" in matched_content or "电子签章" in matched_content:
                            status = "✅ 符合要求"
                        else:
                            status = f"⚠️ 未检测到电子印章/签字，建议人工核验（条款: {条款号}）"
                    else:
                        status = "✅ 符合要求"
                else:
                    status = f"❌ 章节内容为空: {sec_title}"
            else:
                if any(x in 要求 for x in ["印章", "签字", "签章"]):
                    status = f"⚠️ 条款要求电子印章/签字，但未找到对应章节: {core_req}，请人工核验"
                else:
                    status = f"❌ 未找到相关内容: {core_req}"

        results.append({
            "条款号": 条款号,
            "要求": 要求,
            "结果": status
        })

    # 添加缺失/空章节提示
    for missing in missing_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件必须包含目录项: {missing}",
            "结果": f"❌ 缺少目录项: {missing}"
        })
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
    # response = get_catalog_from_knowledge_shangwu()
    # res = get_catalog_from_knowledge_jishu()
    # print('get_catalog_from_knowledge_jishu=====', res)
    results = check_bid(file_path)

    # 只输出不符合要求的条款
    for r in results:
        print("条款:", r["条款号"])
        print("要求:", r["要求"])
        print("结果:", r["结果"])
        print("-" * 50)


