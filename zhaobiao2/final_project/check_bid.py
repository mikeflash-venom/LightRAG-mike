# from knowledge_base import get_catalog_from_knowledge_tiaokuan, get_catalog_from_knowledge_base
# from utils import read_docx, is_effective_content, is_similar, normalize_title, split_by_catalog, extract_bid_amount
# from llm_utils import check_with_llm
# import re
# from difflib import SequenceMatcher
#
# def check_bid(file_path):
#     catalog = get_catalog_from_knowledge_base()
#     text = read_docx(file_path)
#     sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
#     results = []
#
#     BID_REQUIREMENTS = get_catalog_from_knowledge_tiaokuan()
#
#     for req in BID_REQUIREMENTS:
#         条款号 = req.get("条款号", "-")
#         要求 = req.get("要求", "")
#         数值限制 = req.get("数值限制", None)
#
#         core_req = re.sub(r"必须.*", "", 要求)
#         core_req = re.sub(r"[：:\s。]", "", core_req)
#
#         matched_content = None
#         for sec_title, sec_content in sections.items():
#             if core_req in sec_title or SequenceMatcher(None, core_req, sec_title).ratio() >= 0.7:
#                 matched_content = sec_content
#                 break
#
#         if 数值限制 is not None:
#             bid_amount = extract_bid_amount(text)
#             数值限制_float = float(数值限制)
#             status = (
#                 "❌ 未找到投标总报价"
#                 if bid_amount is None
#                 else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
#                 if bid_amount > 数值限制_float
#                 else "✅ 符合要求"
#             )
#         else:
#             if matched_content:
#                 if is_effective_content(matched_content):
#                     # 检查印章/签字
#                     if any(x in 要求 for x in ["印章", "签字", "签章"]):
#                         if "电子印章" in matched_content or "电子签章" in matched_content:
#                             status = "✅ 符合要求"
#                         else:
#                             status = f"⚠️ 未检测到电子印章/签字，建议人工核验（条款: {条款号}）"
#                     else:
#                         status = "✅ 符合要求"
#                 else:
#                     status = f"❌ 章节内容为空: {sec_title}"
#             else:
#                 if any(x in 要求 for x in ["印章", "签字", "签章"]):
#                     status = f"⚠️ 条款要求电子印章/签字，但未找到对应章节: {core_req}，请人工核验"
#                 else:
#                     status = f"❌ 未找到相关内容: {core_req}"
#
#         results.append({
#             "条款号": 条款号,
#             "要求": 要求,
#             "结果": status
#         })
#
#     # 添加缺失/空章节提示
#     for missing in missing_sections:
#         results.append({
#             "条款号": "-",
#             "要求": f"投标文件必须包含目录项: {missing}",
#             "结果": f"❌ 缺少目录项: {missing}"
#         })
#     for empty in empty_sections:
#         results.append({
#             "条款号": "-",
#             "要求": f"投标文件目录项 {empty} 必须包含有效内容",
#             "结果": f"❌ 章节内容为空: {empty}"
#         })
#
#     return results



# from knowledge_base import get_catalog_from_knowledge_tiaokuan, get_catalog_from_knowledge_base
# from utils import read_docx, is_effective_content, is_similar, normalize_title, split_by_catalog, extract_bid_amount
# from llm_utils import check_with_llm
# import re
# from difflib import SequenceMatcher
#
# def check_bid(file_path):
#     catalog = get_catalog_from_knowledge_base()
#     text = read_docx(file_path)
#     sections, missing_sections, empty_sections = split_by_catalog(text, catalog)
#     results = []
#
#     BID_REQUIREMENTS = get_catalog_from_knowledge_tiaokuan()
#
#     for req in BID_REQUIREMENTS:
#         条款号 = req.get("条款号", "-")
#         要求 = req.get("要求", "")
#         数值限制 = req.get("数值限制", None)
#
#         core_req = re.sub(r"必须.*", "", 要求)
#         core_req = re.sub(r"[：:\s。]", "", core_req)
#
#         matched_content = None
#         for sec_title, sec_content in sections.items():
#             if core_req in sec_title or SequenceMatcher(None, core_req, sec_title).ratio() >= 0.7:
#                 matched_content = sec_content
#                 break
#
#         if 数值限制 is not None:
#             bid_amount = extract_bid_amount(text)
#             try:
#                 数值限制_float = float(数值限制)
#                 status = (
#                     "❌ 未找到投标总报价"
#                     if bid_amount is None
#                     else f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制_float}"
#                     if bid_amount > 数值限制_float
#                     else "✅ 符合要求"
#                 )
#             except ValueError:
#                 status = f"⚠️ 无效的最高投标限价: {数值限制}，请检查知识库数据"
#         else:
#             if matched_content:
#                 if is_effective_content(matched_content):
#                     # 检查印章/签字
#                     if any(x in 要求 for x in ["印章", "签字", "签章"]):
#                         if "电子印章" in matched_content or "电子签章" in matched_content:
#                             status = "✅ 符合要求"
#                         else:
#                             status = f"⚠️ 未检测到电子印章/签字，建议人工核验（条款: {条款号}）"
#                     else:
#                         status = "✅ 符合要求"
#                 else:
#                     status = f"❌ 章节内容为空: {sec_title}"
#             else:
#                 if any(x in 要求 for x in ["印章", "签字", "签章"]):
#                     status = f"⚠️ 条款要求电子印章/签字，但未找到对应章节: {core_req}，请人工核验"
#                 else:
#                     status = f"❌ 未找到相关内容: {core_req}"
#
#         results.append({
#             "条款号": 条款号,
#             "要求": 要求,
#             "结果": status
#         })
#
#     # 添加缺失/空章节提示
#     for missing in missing_sections:
#         results.append({
#             "条款号": "-",
#             "要求": f"投标文件必须包含目录项: {missing}",
#             "结果": f"❌ 缺少目录项: {missing}"
#         })
#     for empty in empty_sections:
#         results.append({
#             "条款号": "-",
#             "要求": f"投标文件目录项 {empty} 必须包含有效内容",
#             "结果": f"❌ 章节内容为空: {empty}"
#         })
#
#     return results





from knowledge_base import get_catalog_from_knowledge_tiaokuan, get_catalog_from_knowledge_base
from utils import read_docx, is_effective_content, is_similar, normalize_title, split_by_catalog, extract_bid_amount
from llm_utils import check_with_llm
import re
from difflib import SequenceMatcher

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