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



def get_catalog_from_knowledge_tiaokuan():
    query = (
        "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
        "请返回完整的表格或清单，不要省略或改写。"
        "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
        "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
        "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
    )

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

def split_by_catalog1(text, catalog):
    sections = {}
    missing_sections = []
    empty_sections = []

    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]
    print("potential_titles===========", potential_titles[:50])

    for i, title in enumerate(catalog):
        clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()

        found_title = None
        for potential in potential_titles:
            clean_potential = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', potential).strip()
            clean_potential = re.sub(r'\s+', ' ', clean_potential).strip()

            if (clean_title == clean_potential
                or is_similar(clean_title, clean_potential, 0.7)
                or normalize_title(clean_title) == normalize_title(clean_potential)):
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

            if not is_effective_content(section_content):
                empty_sections.append(clean_title)
                print(f"⚠️ 章节内容为空: {clean_title}")
            else:
                print(f"✅ 匹配成功: {clean_title} -> {found_title}, 内容长度: {len(section_content)}")
        else:
            missing_sections.append(clean_title)
            print(f"❌ 未检测到章节: {clean_title}")

    return sections, missing_sections, empty_sections


def split_by_catalog2(text, catalog):
    sections = {}
    missing_sections = []
    empty_sections = []

    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]
    print("potential_titles===========", potential_titles[:50])

    for i, title in enumerate(catalog):
        clean_title = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()

        found_title = None
        for potential in potential_titles:
            clean_potential = re.sub(r'^\d+[.\、]\s*|\s*[：:]\s*|\s*\(.*\)$', '', potential).strip()
            clean_potential = re.sub(r'\s+', ' ', clean_potential).strip()

            if (clean_title == clean_potential
                or is_similar(clean_title, clean_potential, 0.7)
                or normalize_title(clean_title) == normalize_title(clean_potential)):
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

            # ✅ 检查是否有效
            if not is_effective_content(section_content):
                empty_sections.append(clean_title)
                print(f"⚠️ 章节内容为空: {clean_title}")
            else:
                print(f"✅ 匹配成功: {clean_title} -> {found_title}, 内容长度: {len(section_content)}")
        else:
            missing_sections.append(clean_title)
            print(f"❌ 未检测到章节: {clean_title}")

    return sections, missing_sections, empty_sections




def split_by_catalog(text, catalog):
    sections = {}
    missing_sections = []
    empty_sections = []

    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]

    for title in catalog:
        clean_title = re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', '', clean_title)

        matched_title = None
        matched_content = None
        for line in potential_titles:
            line_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', line))
            if clean_title in line_clean or SequenceMatcher(None, clean_title, line_clean).ratio() >= 0.7:
                matched_title = line
                start = text.find(matched_title)
                # 找下一个章节标题
                next_pos = len(text)
                for next_line in potential_titles:
                    next_line_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', next_line))
                    if next_line_clean != line_clean and (clean_title in next_line_clean or SequenceMatcher(None, clean_title, next_line_clean).ratio() < 0.7):
                        pos = text.find(next_line, start + 1)
                        if pos != -1:
                            next_pos = min(next_pos, pos)
                matched_content = text[start:next_pos].strip()
                break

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
def check_bid1(file_path):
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

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        格式检查 = req.get("格式检查", None)

        status = None  # 先置空

        # # 1. 如果是金额限制，严格检查
        # if 数值限制 is not None:
        #     bid_amount = extract_bid_amount(full_text)
        #     数值限制_float = float(数值限制)
        #     print('数值限制_float---------', 数值限制_float)
        #     status = "❌ 未找到投标总报价" if bid_amount is None else \
        #              f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}" if bid_amount > 数值限制_float else \
        #              "✅ 符合要求"


        # 1. 如果是金额限制，严格检查
        if 数值限制 is not None:
            bid_amount = extract_bid_amount(full_text)
            数值限制_float = float(数值限制)
            status = (
                "❌ 未找到投标总报价"
                if bid_amount is None
                else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                if bid_amount > 数值限制_float
                else "✅ 符合要求"
            )

        # 2. 如果是表格类章节（通过关键词识别）
        elif any(kw in 要求 for kw in ["表", "附表", "情况", "业绩", "负责人", "人员"]):
            keyword = re.sub(r"必须.*", "", 要求).strip()
            keyword = keyword.replace("：", "").replace(":", "")

            found_section = None
            for sec in sections.values():
                if keyword in sec:
                    found_section = sec
                    break

            if found_section:
                if is_effective_content(found_section):
                    if any(x in 要求 for x in ["印章", "签字", "签章"]):
                        status = check_with_llm(要求, full_text)
                    else:
                        status = "✅ 找到相关内容，符合要求"
                else:
                    status = f"❌ 内容为空: {keyword}"
            else:
                status = f"❌ 未找到要求的内容: {keyword}"

        # 3. 其他情况用 LLM 判断
        else:
            status = check_with_llm(要求, full_text, 格式检查)





        # # 2. 如果要求里有“表”或“附表”，只要文档里找到关键词就算通过
        # elif "表" in 要求 or "附表" in 要求:
        #     keyword = re.sub(r"必须.*", "", 要求).strip()  # 去掉“必须按xxx提供”只留核心词
        #     keyword = keyword.replace("：", "").replace(":", "")
        #     if any(keyword in section for section in sections.values()):
        #         status = "✅ 找到相关表格，符合要求"
        #     else:
        #         status = f"❌ 未找到要求的表格: {keyword}"





        # elif "表" in 要求 or "附表" in 要求:
        #     keyword = re.sub(r"必须.*", "", 要求).strip()
        #     keyword = keyword.replace("：", "").replace(":", "")
        #     if any(keyword in section for section in sections.values()):
        #         # 如果条款里还包含额外要求（印章、签字等），用 LLM 再做进一步验证
        #         if "印章" in 要求 or "签字" in 要求 or "签章" in 要求:
        #             status = check_with_llm(要求, full_text)
        #         else:
        #             status = "✅ 找到相关表格，符合要求"
        #     else:
        #         status = f"❌ 未找到要求的表格: {keyword}"


        # elif "表" in 要求 or "附表" in 要求:
        #     keyword = re.sub(r"必须.*", "", 要求).strip()
        #     keyword = keyword.replace("：", "").replace(":", "")
        #
        #     found_section = None
        #     for sec in sections.values():
        #         if keyword in sec:
        #             found_section = sec
        #             break
        #
        #     if found_section:
        #         if is_effective_content(found_section):
        #             # 如果条款里还包含额外要求（印章、签字等），用 LLM 再做进一步验证
        #             if "印章" in 要求 or "签字" in 要求 or "签章" in 要求:
        #                 status = check_with_llm(要求, full_text)
        #             else:
        #                 status = "✅ 找到相关表格，符合要求"
        #         else:
        #             status = f"❌ 表格内容为空: {keyword}"
        #     else:
        #         status = f"❌ 未找到要求的表格: {keyword}"
        #
        # # 3. 其他情况用 LLM 判断
        # else:
        #     status = check_with_llm(要求, full_text, 格式检查)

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



def check_bid2(file_path):
    print(f"检查投标文件: {file_path}")
    catalog = get_catalog_from_knowledge_base()
    text = read_docx(file_path)
    print("docx_text===========", text[:500])
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    results = []

    BID_REQUIREMENTS = get_catalog_from_knowledge_tiaokuan()

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        格式检查 = req.get("格式检查", None)

        status = None

        # 1. 如果是金额限制，严格检查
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

        # 2. 非金额类，直接看章节是否缺失或为空
        else:
            # matched = None
            # for sec_title, sec_content in sections.items():
            #     if is_similar(sec_title, 要求, 0.6):
            #         matched = sec_content
            #         break
            # 提取核心目录名（去掉“必须”“按…提供”等）
            core_req = re.sub(r"必须.*", "", 要求).strip()
            core_req = re.sub(r"[：:\s。]", "", core_req)  # 去掉标点
            matched = None

            for sec_title, sec_content in sections.items():
                if is_similar(sec_title, core_req, 0.6) or core_req in sec_title:
                    matched = sec_content
                    break

            # if matched:
            #     if is_effective_content(matched):
            #         status = "✅ 符合要求"
            #     else:
            #         status = f"❌ 章节内容为空: {sec_title}"
            # else:
            #     status = f"❌ 未找到章节: {core_req}"
            #
            # if matched:
            #     if is_effective_content(matched):
            #         status = "✅ 符合要求"
            #     else:
            #         status = f"❌ 章节内容为空: {sec_title}"
            # else:
            #     status = f"❌ 未找到章节: {要求}"
            print('matched===================', matched)

            if matched:
                if not is_effective_content(matched):
                    status = f"❌ 章节内容为空: {sec_title}"
                elif any(x in 要求 for x in ["印章", "签字", "签章"]):
                    # 条款要求印章，但文本里没有电子印章
                    if "电子印章" in matched or "电子签章" in matched:
                        status = "✅ 符合要求"
                    else:
                        status = f"⚠️ 条款要求电子印章/签字，但未检测到，请人工核验（条款: {条款号}）"
                else:
                    status = "✅ 符合要求"
            else:
                # 没找到章节
                if any(x in 要求 for x in ["印章", "签字", "签章"]):
                    status = f"⚠️ 条款要求电子印章/签字，但未找到章节: {core_req}，请人工核验（条款: {条款号}）"
                else:
                    status = f"❌ 未找到章节: {core_req}"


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
                    status = f"❌ 未找到章节: {core_req}"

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
    results = check_bid(file_path)

    # 只输出不符合要求的条款
    for r in results:
        print("条款:", r["条款号"])
        print("要求:", r["要求"])
        print("结果:", r["结果"])
        print("-" * 50)
