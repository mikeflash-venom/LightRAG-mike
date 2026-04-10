import re
import subprocess
import json
# from zhaobiao2.test.lightrag_api_zhaobiao1 import rag, QueryParam
# from zhaobiao2.test.lightrag_api_zhaobiao2 import rag as my_rag, QueryParam as MyQueryParam
# from zhaobiao2.test.lightrag_api_zhaobiao3 import rag as my_rag3, QueryParam as MyQueryParam3

def markdown_json_to_list(md_text: str):
    """解析Markdown中的JSON内容"""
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
#     """获取评标办法中的初步评审标准"""
#     query = (
#         "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
#         "请返回完整的表格或清单，不要省略或改写。"
#         "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
#         "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
#         "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
#     )
#     response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
#     print("response**********************", response)
#     try:
#         res = markdown_json_to_list(response)
#     except Exception:
#         print("⚠️ 没有 JSON 格式，尝试按行解析")
#         res = []
#         for line in response.splitlines():
#             if line.strip():
#                 res.append({"要求": line.strip()})
#     cleaned_res = []
#     for item in res:
#         if isinstance(item, dict):
#             要求 = item.get("要求", "").replace("\n", "").strip()
#             match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
#             if match:
#                 item["数值限制"] = float(match.group(1).replace(",", ""))
#             elif str(item.get("数值限制", "")).isdigit():
#                 item["数值限制"] = float(item["数值限制"])
#             cleaned_res.append(item)
#     shangwu_items = get_catalog_from_knowledge_shangwu()
#     if shangwu_items:
#         for i, item in enumerate(shangwu_items, start=1):
#             cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})
#     jishu_items = get_catalog_from_knowledge_jishu()
#     if jishu_items:
#         for i, item in enumerate(jishu_items, start=1):
#             cleaned_res.append({"条款号": f"技术标-{i}", "要求": item})
#     print("res**********************", cleaned_res)
#     return cleaned_res
#
# def get_catalog_from_knowledge_shangwu():
#     """获取商务标评分项目"""
#     query = (
#         "评标办法的 商务标详细评审标准内容中评分项目有哪些？只需要评分项名称"
#     )
#     response = my_rag.query(query, param=MyQueryParam(mode="mix", top_k=200))
#     print("response************%%%%%%%", response)
#     cleaned_items = []
#     for line in response.splitlines():
#         line = line.strip()
#         if re.match(r"^\d+[\.\、]", line):
#             item = re.sub(r"^\d+[\.\、]\s*", "", line)
#             cleaned_items.append(item)
#     return cleaned_items
#
# def get_catalog_from_knowledge_jishu():
#     """获取技术标评分项目"""
#     query = (
#         "评标办法的 技术标详细评审标准内容中评分项目有哪些？？只需要评分项名称"
#     )
#     response = my_rag3.query(query, param=MyQueryParam3(mode="mix", top_k=200))
#     print("MyQueryParam3=====================", response)
#     cleaned_items = []
#     for line in response.splitlines():
#         line = line.strip()
#         if re.match(r"^\d+[\.\、]", line):
#             item = re.sub(r"^\d+[\.\、]\s*", "", line)
#             cleaned_items.append(item)
#     return cleaned_items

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
#     response = result.stdout
#     if not response:
#         raise ValueError("知识库查询返回空输出，请检查 lightrag_api_zhaobiao.py 或环境配置")
#     catalog_lines = [line.strip() for line in response.splitlines()
#                      if line.strip() and re.match(r'^\d+\.\s*\S+', line)]
#     print("catalog_lines===========", catalog_lines)
#     if not catalog_lines or len(catalog_lines) < 2:
#         raise ValueError(f"无法提取有效的目录项，提取到的行: {catalog_lines}")
#     catalog = [re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', line)
#                for line in catalog_lines]
#     print("catalog===========", catalog)
#     if not catalog:
#         raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")
#     return catalog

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

    catalog_lines = []
    for line in response.splitlines():
        line = line.strip()
        if line and re.match(r'^\|\s*\d+\s*\|', line):
            parts = [p.strip() for p in line.split("|") if p.strip()]
            if len(parts) >= 3:
                catalog_lines.append(parts[-1])  # 提取标准列
        elif line and re.match(r'^\d+\.\s*\S+', line):
            catalog_lines.append(line)

    print("catalog_lines===========", catalog_lines)
    if not catalog_lines or len(catalog_lines) < 2:
        raise ValueError(f"无法提取有效的目录项，提取到的行: {catalog_lines}")

    catalog = [re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', line).strip()
               for line in catalog_lines]
    print("catalog===========", catalog)
    if not catalog:
        raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")

    return catalog

# def tiaokuai():
#     res_tiaokuai =  """ [{'条款号': '3.1.1（1）', '要求': '投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印、法定代表人电子印章。'},
#     {'条款号': '3.1.1（2）', '要求': '设计费用清单必须按招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（3）', '要求': '法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。'},
#     {'条款号': '3.1.1（4）, '要求': '法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
#     {'条款号': '3.1.1（7）', '要求': '投标人概况必须按招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（8）', '要求': '投标人近年财务状况表须提供。'},
#     {'条款号': '3.1.1（9）', '要求': '投标人类似业绩必须按招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（10）','要求': '投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（11）', '要求': '项目负责人必须招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（13）', '要求': '其他人员汇总表必须按招标文件规定格式完整提供。'},
#     {'条款号': '3.1.1（14）', '要求': '设计质量、进度、后期服务保证措施必须提供。'},
#     {'条款号': '3.1.1（15）', '要求': '投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
#     {'条款号': '3.1.1（16）', '要求': '设计方案必须提供。'},
#     {'条款号': '3.2.4', '要求': '投标报价不得高于最高投标限价。', '数值限制': 3000000.0},
#     {'条款号': '3.4.2', '要求': '投标人缴纳的投标保证金满足招标文件规定。', '数值限制': 35000.00},
#     {'条款号': '3.4.3', '要求': '投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。'},
#     {'条款号': '3.4.4', '要求': '投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。',
#     {'条款号': '商务标-1', '要求': '投标人概况'},
#     {'条款号': '商务标-2', '要求': '投标人类似业绩'},
#     {'条款号': '商务标-3', '要求': '项目负责人'},
#     {'条款号': '商务标-4', '要求': '项目负责人类似业绩'},
#     {'条款号': '商务标-5', '要求': '其他人员汇总表中有结构、电气、设备、给排水、绿化、园建等设计人员'},
#     {'条款号': '商务标-6', '要求': '设计质量、进度和后期服务保证措施'},
#     {'条款号': '技术标-1', '要求': '设计方案构思'},
#     {'条款号': '技术标-2', '要求': '总平面规划'},
#     {'条款号': '技术标-3', '要': '使用功能'},
#     {'条款号': '技术标-4', '要求': '设计方案经济性'},
#     {'条款号': '技术标-5', '要求': '结构设计'},
#     {'条款号':   '技术标-6', '要求': '电气、给排水等专项设计'},
#     {'条款号': '技术标-7', '要求': '现场服务方案'}]"""
#     return res_tiaokuai

def tiaokuai():
    return [
        {'条款号': '3.1.1（1）', '要求': '投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        {'条款号': '3.1.1（2）', '要求': '设计费用清单必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（3）', '要求': '法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。'},
        {'条款号': '3.1.1（4）', '要求': '法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        {'条款号': '3.1.1（7）', '要求': '投标人概况必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（8）', '要求': '投标人近年财务状况表必须提供。'},
        {'条款号': '3.1.1（9）', '要求': '投标人类似业绩必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（10）', '要求': '投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（11）', '要求': '项目负责人必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（13）', '要求': '其他人员汇总表必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（14）', '要求': '设计质量、进度、后期服务保证措施必须提供。'},
        {'条款号': '3.1.1（15）', '要求': '投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        {'条款号': '3.1.1（16）', '要求': '设计方案必须提供。'},
        {'条款号': '3.2.4', '要求': '投标报价不得高于最高投标限价。', '数值限制': 3000000.0},
        {'条款号': '3.4.2', '要求': '投标人缴纳的投标保证金满足招标文件规定。', '数值限制': 35000.00},
        {'条款号': '3.4.3', '要求': '设计服务期限必须满足招标文件要求。'},
        {'条款号': '3.4.4', '要求': '投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。'},
        {'条款号': '商务标-1', '要求': '投标人概况'},
        {'条款号': '商务标-2', '要求': '投标人类似业绩'},
        {'条款号': '商务标-3', '要求': '项目负责人'},
        {'条款号': '商务标-4', '要求': '项目负责人类似业绩'},
        {'条款号': '商务标-5', '要求': '其他人员汇总表中有结构、电气、设备、给排水、绿化、园建等设计人员'},
        {'条款号': '商务标-6', '要求': '设计质量、进度和后期服务保证措施'},
        {'条款号': '技术标-1', '要求': '设计方案构思'},
        {'条款号': '技术标-2', '要求': '总平面规划'},
        {'条款号': '技术标-3', '要求': '使用功能'},
        {'条款号': '技术标-4', '要求': '设计方案经济性'},
        {'条款号': '技术标-5', '要求': '结构设计'},
        {'条款号': '技术标-6', '要求': '电气、给排水等专项设计'},
        {'条款号': '技术标-7', '要求': '现场服务方案'}
    ]

from test1 import extract_candidate_sections, pick_best_with_llm, clean_pdf_noise, simplify_with_llm


# def zige_shengcha(pdf_path):
#
#     pdf_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"
#     candidates = extract_candidate_sections(pdf_path)
#
#     if not candidates:
#         print("没有找到【资格审查资料】候选段落。")
#     else:
#         best_section = pick_best_with_llm(candidates)
#         print("---- 最佳正文段落 ----")
#         print(best_section)
#         res = clean_pdf_noise(best_section)
#         print("---- 预清洗结果 ----")
#         print(res)
#
#         simplified = simplify_with_llm(res)
#         print("---- 最终简化结果 ----")
#         print(simplified)
