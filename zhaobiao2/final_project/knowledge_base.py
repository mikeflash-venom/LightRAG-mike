# import re
# import subprocess
# import json
# from test.lightrag_api_zhaobiao1 import rag, QueryParam
# from test.lightrag_api_zhaobiao2 import rag as my_rag, QueryParam as MyQueryParam
# from test.lightrag_api_zhaobiao3 import rag as my_rag3, QueryParam as MyQueryParam3
#
# def markdown_json_to_list(md_text: str):
#     """解析Markdown中的JSON内容"""
#     match = re.search(r"```json\s*(.*?)\s*```", md_text, re.DOTALL)
#     if not match:
#         raise ValueError("未找到 JSON 代码块，原始内容：\n" + md_text[:500])
#     json_str = match.group(1).strip()
#     try:
#         return json.loads(json_str)
#     except json.JSONDecodeError as e:
#         print("解析失败，内容如下：")
#         print(json_str)
#         raise
#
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
#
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


import re
import subprocess
import json
from zhaobiao2.test.lightrag_api_zhaobiao1 import rag, QueryParam
from zhaobiao2.test.lightrag_api_zhaobiao2 import rag as my_rag, QueryParam as MyQueryParam
from zhaobiao2.test.lightrag_api_zhaobiao3 import rag as my_rag3, QueryParam as MyQueryParam3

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

def get_catalog_from_knowledge_tiaokuan():
    """获取评标办法中的初步评审标准"""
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
            match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
            if match:
                item["数值限制"] = float(match.group(1).replace(",", ""))
            elif str(item.get("数值限制", "")).isdigit():
                item["数值限制"] = float(item["数值限制"])
            cleaned_res.append(item)
    shangwu_items = get_catalog_from_knowledge_shangwu()
    if shangwu_items:
        for i, item in enumerate(shangwu_items, start=1):
            cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})
    jishu_items = get_catalog_from_knowledge_jishu()
    if jishu_items:
        for i, item in enumerate(jishu_items, start=1):
            cleaned_res.append({"条款号": f"技术标-{i}", "要求": item})
    print("res**********************", cleaned_res)
    return cleaned_res

def get_catalog_from_knowledge_shangwu():
    """获取商务标评分项目"""
    query = (
        "评标办法的 商务标详细评审标准内容中评分项目有哪些？只需要评分项名称"
    )
    response = my_rag.query(query, param=MyQueryParam(mode="mix", top_k=200))
    print("response************%%%%%%%", response)
    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        if re.match(r"^\d+[\.\、]", line):
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)
    return cleaned_items

def get_catalog_from_knowledge_jishu():
    """获取技术标评分项目"""
    query = (
        "评标办法的 技术标详细评审标准内容中评分项目有哪些？？只需要评分项名称"
    )
    response = my_rag3.query(query, param=MyQueryParam3(mode="mix", top_k=200))
    print("MyQueryParam3=====================", response)
    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        if re.match(r"^\d+[\.\、]", line):
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)
    return cleaned_items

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
    catalog_lines = [line.strip() for line in response.splitlines()
                     if line.strip() and re.match(r'^\d+\.\s*\S+', line)]
    print("catalog_lines===========", catalog_lines)
    if not catalog_lines or len(catalog_lines) < 2:
        raise ValueError(f"无法提取有效的目录项，提取到的行: {catalog_lines}")
    catalog = [re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', line)
               for line in catalog_lines]
    print("catalog===========", catalog)
    if not catalog:
        raise ValueError("生成的目录列表为空，请检查正则表达式或 response 内容")
    return catalog