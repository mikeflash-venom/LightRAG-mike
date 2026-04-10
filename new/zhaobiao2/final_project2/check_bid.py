from knowledge_base import tiaokuai, get_catalog_from_knowledge_base, zige_shengcha
from utils import read_docx, is_effective_content, is_similar, split_by_catalog, extract_bid_amount
from llm_utils import check_with_llm
import re
from difflib import SequenceMatcher
from llm_normal import semantic_match


def normalize_title(s: str) -> str:
    s = re.sub(r"[：:\s。\-_]", "", s)  # 移除破折号、下划线等
    s = re.sub(r"(表|表格)$", "", s)
    return s.strip()

def dedup_content(content: str) -> str:
    lines = content.splitlines()
    deduped_lines = []
    seen_table_rows = set()
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            deduped_lines.append(line)
            continue
        if '|' in line_strip:
            if line_strip in seen_table_rows:
                continue
            seen_table_rows.add(line_strip)
        deduped_lines.append(line)
    return "\n".join(deduped_lines)



import difflib

def find_best_section_title(cand_title: str, section_titles: list, cutoff: float = 0.6):
    """
    在已有章节标题里找和 cand_title 最相似的标题
    :param cand_title: 大模型返回的章节标题
    :param section_titles: sections.keys()
    :param cutoff: 相似度阈值（0~1）
    """
    matches = difflib.get_close_matches(cand_title, section_titles, n=1, cutoff=cutoff)
    if matches:
        return matches[0]
    return None

from openai import OpenAI

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)

# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.wlai.vip/v1"
# )

# 人工核查所有人员证件、合同、截图、审计报告是否完整

import json

def analyze_requirement_with_sections(requirement, matched_sections):
    """
    requirement: 当前条款的要求文本
    matched_sections: List of (章节标题, 内容)
    返回大模型的分析结果（针对每个章节 + 整体结论）, 以 JSON 格式返回
    """
    # 组合章节内容，每个章节独立分析
    section_texts = "\n\n".join([f"{title}:\n{content}" for title, content in matched_sections])

    prompt = f"""
你是文档审查助手。

条款要求：
{requirement}

对应章节内容：
{section_texts}

请严格分析：
1. 对每个章节内容判断是否满足条款要求，并标明章节标题。
2. 特别注意条款涉及签字、盖章、电子印章等内容，内容完整但缺少签字/盖章/电子印章 → "形式上符合要求，建议人工进一步核查"。
3. 【学历证特殊处理】：如果条款涉及学历要求，仅需确认是否存在相关人员的学历/学位证书即可通过，无需比对专业等。
4. 【特殊规则 - 投标人近年财务状况表】：
    - 需在“整体结论”中明确提示：**“形式上已提供，建议人工进一步核查审计机构、签章、数据真实性”**。
5. **营业执照识别规则**：
   - 只要文件中出现【这是一张营业执照】、【这是一张工程设计资质证书】等关键词，即视为“已提供营业执照”“和“工程设计资质证书”：
6. 最后给出整体结论，明确说明是否符合要求（包含'符合'或'不符合'）。
7. 输出格式为 JSON 对象，包含以下字段：
   - "条款号": 条款编号（根据输入推测，若无则用 "-"）
   - "要求": 条款的具体要求
   - "章节分析": 数组，包含每个章节的分析，格式为对象，包含：
     - "章节标题": 章节标题
     - "判断": 是否满足要求（"满足要求" 或 "不符合要求"）
     - "说明": 分析说明
   - "整体结论": 整体判断结果
6. 只输出 JSON 数据，不要包含多余文本或解释。
"""

#---------------------------


#--------------------------




    # prompt = f"""
    # 你是专业投标文件审查助手，需区分 **形式合规** 与 **实质合规**。
    #
    # 条款要求：
    # {requirement}
    #
    # 对应章节内容：
    # {section_texts}
    #
    # 【判断规则】：
    #
    # 1. **内容形式检查**：
    #    - 对每个章节内容判断是否满足条款要求，并标明章节标题。
    #
    # 2. **关键要素检查**（签字、盖章、电子印章）：
    #    - 必须明确出现：'电子印章'、'公章'、'签字'、'加盖'、'法定代表人签字' 等
    #    - **如果缺失** → 不能判“完全符合”
    #
    # 3. **特殊条款宽松处理**：
    #    - 【学历证】：只要有“学位证书”“毕业证”扫描件 → 满足要求
    #    - 【财务状况表】：只要有年度财务数据表格 → 形式满足
    #    - 【营业执照/资质证书】：出现“营业执照”“统一社会信用代码”“设计资质”等 → 形式满足
    #
    # 4. **判断词规范（必须使用）**：
    #    - "形式符合" → 内容完整
    #    - "形式符合，但缺印章" → 内容有，印章无
    #    - "不符合要求" → 内容缺失
    #
    # 5. **整体结论规范（必须包含）**：
    #    - 如果是“形式符合，但缺印章” → 必须写：
    #      > "形式上符合要求，建议人工进一步核查电子印章/签字/审计机构盖章等"
    #    - 如果是“形式符合” → 写 "符合要求"
    #    - 如果是“不符合要求” → 写 "不符合要求（原因）"
    #
    # 6. 最后给出整体结论，明确说明是否符合要求（包含'符合'或'不符合'）。
    #
    # 【输出严格 JSON】：
    # {{
    #   "条款号": "提取或推测（如 .1.1（1） 或 -）",
    #   "要求": "{requirement}",
    #   "章节分析": [
    #     {{
    #       "章节标题": "章节标题",
    #       "判断": "形式符合" 或 "形式符合，但缺印章" 或 "不符合要求",
    #       "说明": "具体说明哪些内容符合，缺什么"
    #     }}
    #   ],
    #   "整体结论": "形式上符合要求，建议人工进一步核查电子印章和法定代表人电子印章"
    #   "整体结论": 整体判断结果
    #
    # }}
    #
    # **只输出 JSON！禁止任何其他文字、Markdown、解释！**
    # """


    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw_output = resp.choices[0].message.content.strip()
    # 移除可能的代码块标记
    raw_output = re.sub(r"^```[a-zA-Z]*\n?", "", raw_output)
    raw_output = re.sub(r"\n?```$", "", raw_output)

    try:
        result = json.loads(raw_output)
        return result
    except json.JSONDecodeError as e:
        print(f"⚠️ JSON解析失败: {e}, 原始输出: {raw_output}")
        # 返回默认结构
        return {
            "条款号": "-",
            "要求": requirement,
            "章节分析": [],
            "整体结论": "解析错误"
        }


def cut_section_content(title: str, content: str):
    """
    输入一个章节的原始内容，裁剪掉后面多余的章节
    """
    # 章节号（比如 "11、项目负责人" -> "11"）
    m = re.match(r"^(\d+)[、.]", content.strip())
    if not m:
        return content

    current_num = int(m.group(1))

    # 找下一个章节的起始位置
    pattern = re.compile(rf"^({current_num+1})[、.]", re.MULTILINE)
    next_match = pattern.search(content)
    if next_match:
        return content[:next_match.start()].strip()
    return content.strip()



def check_bid(toubiao_path, zhaobiao_path, filename_extra):
    catalog = get_catalog_from_knowledge_base()
    print('toubiao_path====================================================', toubiao_path)

    sections, missing_sections, empty_sections = split_by_catalog(toubiao_path, catalog)
    # print('sections', sections)
    results = []
    BID_REQUIREMENTS = zige_shengcha(zhaobiao_path)

    section_titles = list(sections.keys())  # 获取所有章节标题
    print("section_titles===========", section_titles)  # 调试：打印章节标题

    for idx, req in enumerate(BID_REQUIREMENTS):
        if not isinstance(req, dict):
            continue

        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        core_req = re.sub(r"必须.*|中有.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req).strip()

        matched_sections = []

        # 1. 用 LLM 找相关章节（semantic_match + 模糊匹配）
        matches = semantic_match(要求, sections)
        print(f"条款 {条款号} 清洗后的 matches:", matches)

        for cand_title in semantic_match(要求, sections):
            clean_title = cand_title.strip(" \"“”")

            # 精确匹配 + 模糊匹配
            if clean_title in sections:
                best_match_title = clean_title
            else:
                best_match_title = find_best_section_title(clean_title, list(sections.keys()))

            if best_match_title:
                best_match_content = dedup_content(sections[best_match_title])
                best_match_content = cut_section_content(best_match_title, best_match_content)
                matched_sections.append((best_match_title, best_match_content))
            else:
                print(f"⚠️ 未找到匹配章节: {clean_title}")

        # 送给大模型分析整个条款
        if matched_sections:
            analysis_result = analyze_requirement_with_sections(要求, matched_sections)
            print(f"\n=== 条款 {条款号} 分析结果 ===\n{analysis_result}")
            # 假设 analysis_result 是 JSON 格式，提取整体结论
            if isinstance(analysis_result, dict) and "整体结论" in analysis_result:
                整体结论 = analysis_result["整体结论"]
            else:
                整体结论 = "无结论"  # 如果解析失败，设置默认值
            status = analysis_result  # 保留完整分析结果作为状态
        else:
            status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "未找到匹配章节"}
            整体结论 = "未找到匹配章节"

        # 3. 如果是数值限制类条款，覆盖 status（注释掉的代码保持不变，但改为 JSON 格式）
        if 数值限制 is not None:
            bid_amount = extract_bid_amount(toubiao_path)
            try:
                数值限制_float = float(数值限制)
                if bid_amount is None:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "❌ 未找到投标总报价"}
                    整体结论 = "❌ 未找到投标总报价"
                elif bid_amount > 数值限制_float:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"}
                    整体结论 = f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                else:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "✅ 符合要求"}
                    整体结论 = "✅ 符合要求"
            except ValueError:
                status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": f"⚠️ 无效的最高投标限价: {数值限制}"}
                整体结论 = f"⚠️ 无效的最高投标限价: {数值限制}"

        # 4. 记录结果
        results.append({
            "条款号": 条款号,
            "要求": 要求,
            "结果": status,
            "整体结论": 整体结论 + ";人工核查所有人员证件、合同、截图、审计报告是否完整"  # 添加整体结论字段
        })
        print('results===================', results)

    return results  # 将 return 移到循环外部






def check_bid1(temp_path_docx, toubiao_path, zhaobiao_path, filename_extra):
    from utils import read_docx
    catalog = get_catalog_from_knowledge_base()
    print('toubiao_path====================================================')

    sections, missing_sections, empty_sections = split_by_catalog(toubiao_path, catalog)
    print('missing_sections===================================', missing_sections)
    results = []
    BID_REQUIREMENTS = zige_shengcha(zhaobiao_path)

    section_titles = list(sections.keys())  # 获取所有章节标题
    print("section_titles===========", section_titles)  # 调试：打印章节标题
    #---------------------------通过目录内容分析word文件，分明进行保存

    #results_docx = read_docx(temp_path_docx)

    #---------------------------

    for idx, req in enumerate(BID_REQUIREMENTS):
        if not isinstance(req, dict):
            continue

        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        core_req = re.sub(r"必须.*|中有.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req).strip()

        matched_sections = []

        # 1. 用 LLM 找相关章节（semantic_match + 模糊匹配）
        matches = semantic_match(要求, sections)
        print(f"条款 {条款号} 清洗后的 matches:", matches)

        for cand_title in semantic_match(要求, sections):
            clean_title = cand_title.strip(" \"“”")

            # 精确匹配 + 模糊匹配
            if clean_title in sections:
                best_match_title = clean_title
            else:
                best_match_title = find_best_section_title(clean_title, list(sections.keys()))

            if best_match_title:
                best_match_content = dedup_content(sections[best_match_title])
                best_match_content = cut_section_content(best_match_title, best_match_content)
                matched_sections.append((best_match_title, best_match_content))
            else:
                print(f"⚠️ 未找到匹配章节: {clean_title}")

        # 送给大模型分析整个条款
        if matched_sections:
            analysis_result = analyze_requirement_with_sections(要求, matched_sections)
            print(f"\n=== 条款 {条款号} 分析结果 ===\n{analysis_result}")
            # 假设 analysis_result 是 JSON 格式，提取整体结论
            if isinstance(analysis_result, dict) and "整体结论" in analysis_result:
                整体结论 = analysis_result["整体结论"]
            else:
                整体结论 = "无结论"  # 如果解析失败，设置默认值
            status = analysis_result  # 保留完整分析结果作为状态
        else:
            status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "未找到匹配章节"}
            整体结论 = "未找到匹配章节"

        # 3. 如果是数值限制类条款，覆盖 status（注释掉的代码保持不变，但改为 JSON 格式）
        if 数值限制 is not None:
            bid_amount = extract_bid_amount(toubiao_path)
            try:
                数值限制_float = float(数值限制)
                if bid_amount is None:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "❌ 未找到投标总报价"}
                    整体结论 = "❌ 未找到投标总报价"
                elif bid_amount > 数值限制_float:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"}
                    整体结论 = f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                else:
                    status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": "✅ 符合要求"}
                    整体结论 = "✅ 符合要求"
            except ValueError:
                status = {"条款号": 条款号, "要求": 要求, "章节分析": [], "整体结论": f"⚠️ 无效的最高投标限价: {数值限制}"}
                整体结论 = f"⚠️ 无效的最高投标限价: {数值限制}"

        # 4. 记录结果
        results.append({
            "条款号": 条款号,
            "要求": 要求,
            "结果": status,
            "整体结论": 整体结论  # 添加整体结论字段
        })
        print('results===================', results)

    return results  # 将 return 移到循环外部







