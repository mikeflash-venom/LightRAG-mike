from knowledge_base import tiaokuai, get_catalog_from_knowledge_base
from utils import read_docx, is_effective_content, is_similar, split_by_catalog, extract_bid_amount

# from utils import read_docx, is_effective_content, is_similar, normalize_title, split_by_catalog, extract_bid_amount

from llm_utils import check_with_llm
import re
from difflib import SequenceMatcher

def check_bid1(file_path):
    catalog = get_catalog_from_knowledge_base()
    text = read_docx(file_path)
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    results = []
    print('sections************************', sections)

    BID_REQUIREMENTS = tiaokuai()
    print('BID_REQUIREMENTS=====', BID_REQUIREMENTS)

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        print('$$$$$$$$$', 条款号)

        core_req = re.sub(r"必须.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req)

        matched_content = None
        for sec_title, sec_content in sections.items():
            if core_req in sec_title or SequenceMatcher(None, core_req, sec_title).ratio() >= 0.7:
                matched_content = sec_content
                break

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(text)
            try:
                数值限制_float = float(数值限制)
                status = (
                    "❌ 未找到投标总报价"
                    if bid_amount is None
                    else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                    if bid_amount > 数值限制_float
                    else "✅ 符合要求"
                )
            except ValueError:
                status = f"⚠️ 无效的最高投标限价: {数值限制}，请检查知识库数据"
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








def check_bid2(file_path):
    catalog = get_catalog_from_knowledge_base()
    text = read_docx(file_path)
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    results = []

    BID_REQUIREMENTS = tiaokuai()
    print('BID_REQUIREMENTS=====', BID_REQUIREMENTS)

    for req in BID_REQUIREMENTS:
        print('req_type===========', type(req), 'req_content===========', req)
        if not isinstance(req, dict):
            print(f"警告：跳过无效条款，req={req}")
            continue

        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        print('$$$$$$$$$', 条款号)

        core_req = re.sub(r"必须.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req)

        matched_content = None
        for sec_title, sec_content in sections.items():
            if core_req in sec_title or SequenceMatcher(None, core_req, sec_title).ratio() >= 0.7:
                matched_content = sec_content
                break

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(text)
            try:
                数值限制_float = float(数值限制)
                status = (
                    "❌ 未找到投标总报价"
                    if bid_amount is None
                    else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                    if bid_amount > 数值限制_float
                    else "✅ 符合要求"
                )
            except ValueError:
                status = f"⚠️ 无效的最高投标限价: {数值限制}，请检查知识库数据"
        elif 条款号 == "商务标-5":
            # 特殊处理其他人员汇总表
            required_roles = ["结构", "电气", "设备", "给排水", "绿化", "园建"]
            if matched_content:
                prompt = f"""
                你是一名招标文件审核专家。
                请判断以下投标文件内容是否满足条款要求：
                条款要求: {要求}
                投标文件内容（部分）: {matched_content[:2000]}
                验证表格是否包含以下设计人员：{', '.join(required_roles)}
                请输出格式:
                ✅ 符合要求
                ❌ 不符合要求，缺少设计人员：{列出缺失人员}
                只输出结果，不要其他解释。
                """
                status = check_with_llm(prompt)
            else:
                status = f"❌ 未找到其他人员汇总表: {core_req}"
        else:
            if matched_content:
                if is_effective_content(matched_content):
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

    print("adding_missing_sections_to_results===========", missing_sections)
    for missing in missing_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件必须包含目录项: {missing}",
            "结果": f"❌ 缺少目录项: {missing}"
        })
    print("adding_empty_sections_to_results===========", empty_sections)
    for empty in empty_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件目录项 {empty} 必须包含有效内容",
            "结果": f"❌ 章节内容为空: {empty}"
        })

    print("results===========", results)
    return results



def check_bid444444444444(file_path):
    catalog = get_catalog_from_knowledge_base()
    print("catalog===========", catalog)
    text = read_docx(file_path)
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    print("sections===========", {k: v[:100] for k, v in sections.items()})  # 截断内容以便调试
    print('sections*****************', sections)
    results = []

    BID_REQUIREMENTS = tiaokuai()
    print('BID_REQUIREMENTS=====', BID_REQUIREMENTS)

    # for req in BID_REQUIREMENTS:
    #     print('req_type===========', type(req), 'req_content===========', req)
    #     if not isinstance(req, dict):
    #         print(f"警告：跳过无效条款，req={req}")
    #         continue
    #
    #     条款号 = req.get("条款号", "-")
    #     要求 = req.get("要求", "")
    #     数值限制 = req.get("数值限制", None)
    #     print('$$$$$$$$$', 条款号)
    #
    #     core_req = re.sub(r"必须.*|中有.*", "", 要求)  # 移除“必须”及“中有...”部分
    #     core_req = re.sub(r"[：:\s。]", "", core_req).strip()
    #     print(f"core_req=========== {条款号}: {core_req}")
    #
    #     matched_content = None
    #     matched_title = None
    #     for sec_title, sec_content in sections.items():
    #         print('sec_title###############################!!!!!!', sec_title)
    #         print('sec_content!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!', sec_content)
    #         sec_content_dedup = dedup_content(sec_content)
    #         sec_content = sec_content_dedup
    #         print('sec_content_dedup____________', sec_content_dedup)
    #         # sec_title_clean = re.sub(r"[：:\s。]", "", sec_title)
    #
    #
    #         # if core_req in sec_title_clean or SequenceMatcher(None, core_req, sec_title_clean).ratio() >= 0.7:
    #         #     matched_content = sec_content
    #         #     matched_title = sec_title
    #         #     print('matched_content#########', matched_content)
    #         #     print('matched_title!!!!!!!!!!!', matched_title)
    #         #
    #         #     print(f"matched=========== {条款号}: {sec_title}")
    #         #     break
    #         core_req = re.sub(r"必须.*|中有.*", "", 要求)
    #         core_req = re.sub(r"[：:\s。（）()]", "", core_req).strip()
    #         print('core_req*********************', core_req)
    #
    #         for sec_title, sec_content in sections.items():
    #             sec_content = dedup_content(sec_content)
    #             sec_title_clean = re.sub(r"[：:\s。（）()]", "", sec_title)
    #
    #             similarity = SequenceMatcher(None, core_req, sec_title_clean).ratio()
    #             print(f"Trying match: '{core_req}' <> '{sec_title_clean}', sim={similarity}")
    #
    #             if core_req in sec_title_clean or similarity >= 0.6:
    #                 matched_content = sec_content
    #                 matched_title = sec_title
    #                 print('matched_content#########', matched_content[:200])  # 截断显示
    #                 print('matched_title!!!!!!!!!!!', matched_title)
    #                 break

    for req in BID_REQUIREMENTS:
        if not isinstance(req, dict):
            print(f"警告：跳过无效条款，req={req}")
            continue

        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)

        # 显示原始要求和处理后的 core_req
        core_req = re.sub(r"必须.*|中有.*", "", 要求)
        core_req = re.sub(r"[：:\s。]", "", core_req).strip()
        print(f"\n处理条款 => 条款号: {条款号}")
        print(f"原始要求: {要求}")
        print(f"core_req: {core_req}")

        matched_content = None
        matched_title = None

        # 尝试匹配每个章节标题
        for sec_title, sec_content in sections.items():
            sec_title_clean = re.sub(r"[：:\s。]", "", sec_title)
            print('sec_title************', sec_title)
            sec_content = dedup_content(sec_content)
            print('sec_content!!!!!!!!!!!!!!!!!!', sec_content)

            sim = SequenceMatcher(None, core_req, sec_title_clean).ratio()
            print('sim%%%%%%%%%%%%%%%', sim)
            print('core_req**********', core_req)
            print('sec_title_clean**********', sec_title_clean)

            print(f"Trying match: '{core_req}' <> '{sec_title_clean}', sim={sim}")
            if core_req in sec_title_clean or sim >= 0.85:
                matched_content = sec_content
                matched_title = sec_title
                print('matched_title#########', matched_title)
                print('matched_content#########', matched_content)
                print('匹配成功！matched_title:', matched_title)
                break
        # 尝试匹配每个章节标题
        # for sec_title, sec_content in sections.items():
        #     print('sec_title###############################!!!!!!', sec_title)
        #     print('sec_content!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!', sec_content)
        #
        #     sec_title_clean = re.sub(r"[：:\s。表格]*", "", sec_title).strip()
        #     core_req_clean = re.sub(r"[：:\s。表格]*", "", core_req).strip()
        #
        #     # 对 sec_content 表格行去重
        #     sec_content = dedup_content(sec_content)
        #
        #     # 多方式匹配
        #     sim = SequenceMatcher(None, core_req_clean, sec_title_clean).ratio()
        #     print(f"Trying match: '{core_req_clean}' <> '{sec_title_clean}', sim={sim}")
        #
        #     if (core_req_clean in sec_title_clean or
        #             sec_title_clean in core_req_clean or
        #             sim >= 0.6):
        #         matched_content = sec_content
        #         matched_title = sec_title
        #         print('matched_content#########', matched_content)
        #         print('matched_title!!!!!!!!!!!', matched_title)
        #         print(f"matched=========== {条款号}: {sec_title}")
        #         break

        # for req in BID_REQUIREMENTS:
        #     if not isinstance(req, dict):
        #         print(f"警告：跳过无效条款，req={req}")
        #         continue
        #
        #     条款号 = req.get("条款号", "-")
        #     要求 = req.get("要求", "")
        #     数值限制 = req.get("数值限制", None)
        #
        #     # 显示原始要求和处理后的 core_req
        #     core_req = re.sub(r"必须.*|中有.*", "", 要求)
        #     core_req = re.sub(r"[：:\s。]", "", core_req).strip()
        #     print(f"\n处理条款 => 条款号: {条款号}")
        #     print(f"原始要求: {要求}")
        #     print(f"core_req: {core_req}")
        #
        #     matched_content = None
        #     matched_title = None
        #
        #     # 尝试匹配每个章节标题
        #     for sec_title, sec_content in sections.items():
        #         sec_title_clean = re.sub(r"[：:\s。]", "", sec_title)
        #         print('sec_title************', sec_title)
        #         sec_content = dedup_content(sec_content)
        #         print('sec_content!!!!!!!!!!!!!!!!!!', sec_content)
        #
        #         sim = SequenceMatcher(None, core_req, sec_title_clean).ratio()
        #         print('sim%%%%%%%%%%%%%%%', sim)
        #         print('core_req**********', core_req)
        #         print('sec_title_clean**********', sec_title_clean)
        #
        #         print(f"Trying match: '{core_req}' <> '{sec_title_clean}', sim={sim}")
        #         if core_req in sec_title_clean or sim >= 0.85:
        #             matched_content = sec_content
        #             matched_title = sec_title
        #             print('matched_title#########', matched_title)
        #             print('matched_content#########', matched_content)
        #             print('匹配成功！matched_title:', matched_title)
        #             break

        # if matched_title:
        #     start_idx = text.find(matched_title)
        #     # 找到下一个条款号
        #     next_match = re.search(r"(?:\n|^)(?:\d+、|\(\d+\))", text[start_idx + len(matched_title):])
        #     if next_match:
        #         end_idx = start_idx + len(matched_title) + next_match.start()
        #     else:
        #         end_idx = len(text)
        #     matched_content = text[start_idx:end_idx].strip()
        #     print('matched_content************************************', matched_content)

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(text)
            try:
                数值限制_float = float(数值限制)
                status = (
                    "❌ 未找到投标总报价"
                    if bid_amount is None
                    else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                    if bid_amount > 数值限制_float
                    else "✅ 符合要求"
                )
            except ValueError:
                status = f"⚠️ 无效的最高投标限价: {数值限制}，请检查知识库数据"
        elif 条款号 == "商务标-5":
            # 特殊处理其他人员汇总表
            required_roles = ["结构", "电气", "设备", "给排水", "绿化", "园建"]
            if matched_content:
                prompt = f"""
                你是一名招标文件审核专家。
                请判断以下投标文件内容是否满足条款要求：
                条款要求: {要求}
                投标文件内容（部分）: {matched_content[:2000]}
                验证表格是否包含以下设计人员：{', '.join(required_roles)}
                请输出格式:
                ✅ 符合要求
                ❌ 不符合要求，缺少设计人员：{列出缺失人员}
                只输出结果，不要其他解释。
                """
                status = check_with_llm(prompt)
            else:
                status = f"❌ 未找到其他人员汇总表: {core_req}"
        else:
            if matched_content:
                if is_effective_content(matched_content):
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

    print("adding_missing_sections_to_results===========", missing_sections)
    for missing in missing_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件必须包含目录项: {missing}",
            "结果": f"❌ 缺少目录项: {missing}"
        })
    print("adding_empty_sections_to_results===========", empty_sections)
    for empty in empty_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件目录项 {empty} 必须包含有效内容",
            "结果": f"❌ 章节内容为空: {empty}"
        })

    print("results===========", results)
    return results


import re
from difflib import SequenceMatcher

def normalize_title(s: str) -> str:
    """
    标题归一化：
    1. 去掉空格、冒号、句号
    2. 忽略“表”“表格”等后缀
    """
    s = re.sub(r"[：:\s。]", "", s)
    s = re.sub(r"(表|表格)$", "", s)
    return s.strip()



def dedup_content(content: str) -> str:
    """
    去掉章节内容中重复的表格行，只对含 '|' 的行去重
    普通文字行保持原样
    """
    lines = content.splitlines()
    deduped_lines = []
    seen_table_rows = set()

    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            deduped_lines.append(line)
            continue

        if '|' in line_strip:  # 表格行去重
            if line_strip in seen_table_rows:
                continue
            seen_table_rows.add(line_strip)

        deduped_lines.append(line)

    return "\n".join(deduped_lines)



def check_bid(file_path):
    catalog = get_catalog_from_knowledge_base()
    print("catalog===========", catalog)
    text = read_docx(file_path)
    sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
    print("sections===========", {k: v[:100] for k, v in sections.items()})  # 截断内容以便调试
    print('sections*****************', sections)
    results = []

    BID_REQUIREMENTS = tiaokuai()
    print('BID_REQUIREMENTS=====', BID_REQUIREMENTS)

    for req in BID_REQUIREMENTS:
        print('req_type===========', type(req), 'req_content===========', req)
        if not isinstance(req, dict):
            print(f"警告：跳过无效条款，req={req}")
            continue

        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        print('$$$$$$$$$', 条款号)

        core_req = re.sub(r"必须.*|中有.*", "", 要求)  # 移除“必须”及“中有...”部分
        core_req = re.sub(r"[：:\s。]", "", core_req).strip()
        print(f"core_req=========== {条款号}: {core_req}")

        matched_content = None
        matched_title = None
        for sec_title, sec_content in sections.items():
            print('sec_title###############################!!!!!!', sec_title)
            sec_content = dedup_content(sec_content)
            print('sec_content!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!', sec_content)
            sec_title_clean = re.sub(r"[：:\s。]", "", sec_title)
            if core_req in sec_title_clean or SequenceMatcher(None, core_req, sec_title_clean).ratio() >= 0.7:
                matched_content = sec_content
                matched_title = sec_title
                print('matched_content#########', matched_content)
                print('matched_title!!!!!!!!!!!', matched_title)

                print(f"matched=========== {条款号}: {sec_title}")
                break

        if 数值限制 is not None:
            bid_amount = extract_bid_amount(text)
            try:
                数值限制_float = float(数值限制)
                status = (
                    "❌ 未找到投标总报价"
                    if bid_amount is None
                    else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
                    if bid_amount > 数值限制_float
                    else "✅ 符合要求"
                )
            except ValueError:
                status = f"⚠️ 无效的最高投标限价: {数值限制}，请检查知识库数据"
        # elif 条款号 == "商务标-5":
        #     required_roles = ["结构", "电气", "设备", "给排水", "绿化", "园建"]
        #     if matched_content:
        #         print(f"matched_content=========== {条款号}: {matched_content}")  # 修改这行来输出完整内容
        #         status = check_with_llm(
        #             requirement_text=要求,
        #             full_text=matched_content[:2000],  # 限制长度以避免超限
        #             format_check=required_roles
        #         )
        #         print(f"llm_status=========== {条款号}: {status}")
        #     else:
        #         status = f"❌ 未找到其他人员汇总表: {core_req}"

        elif 条款号 == "商务标-5":
            required_roles = ["结构", "电气", "设备", "给排水", "绿化", "园建"]
            # 先找章节标题
            for sec_title, sec_content in sections.items():
                if "其他人员汇总表" in normalize_title(sec_title):
                    matched_content = sec_content
                    matched_title = sec_title
                    break

            if matched_content:
                # 检查是否包含所有 required_roles
                missing_roles = [role for role in required_roles if role not in matched_content]
                if not missing_roles:
                    status = "✅ 符合要求"
                else:
                    status = f"❌ 缺少专业人员: {', '.join(missing_roles)}"
            else:
                status = "❌ 未找到其他人员汇总表章节"


        else:
            if matched_content:
                if is_effective_content(matched_content):
                    if any(x in 要求 for x in ["印章", "签字", "签章"]):
                        if "电子印章" in matched_content or "电子签章" in matched_content:
                            status = "✅ 符合要求"
                        else:
                            status = f"⚠️ 未检测到电子印章/签字，建议人工核验（条款: {条款号}）"
                    else:
                        status = "✅ 符合要求"
                else:
                    status = f"❌ 章节内容为空: {matched_title}"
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

    print("adding_missing_sections_to_results===========", missing_sections)
    for missing in missing_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件必须包含目录项: {missing}",
            "结果": f"❌ 缺少目录项: {missing}"
        })
    print("adding_empty_sections_to_results===========", empty_sections)
    for empty in empty_sections:
        results.append({
            "条款号": "-",
            "要求": f"投标文件目录项 {empty} 必须包含有效内容",
            "结果": f"❌ 章节内容为空: {empty}"
        })

    print("results===========", results)
    return results