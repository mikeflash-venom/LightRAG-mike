import re
import subprocess
import json
from pathlib import Path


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



CATALOG_PROMPT_FILE = Path(__file__).parent / "catalog_prompt.txt"
_CATALOG_PROMPT = "投标文件格式的目录所有内容是什么？"


def get_catalog_prompt() -> str:
    return _CATALOG_PROMPT


def set_catalog_prompt(new_prompt: str) -> None:
    global _CATALOG_PROMPT
    if isinstance(new_prompt, str) and new_prompt.strip():
        _CATALOG_PROMPT = new_prompt
        try:
            CATALOG_PROMPT_FILE.write_text(_CATALOG_PROMPT, encoding="utf-8")
        except Exception:
            pass


def _load_catalog_prompt_from_file() -> None:
    global _CATALOG_PROMPT
    try:
        if CATALOG_PROMPT_FILE.exists():
            content = CATALOG_PROMPT_FILE.read_text(encoding="utf-8")
            if content.strip():
                _CATALOG_PROMPT = content
    except Exception:
        pass


_load_catalog_prompt_from_file()


def get_catalog_from_knowledge_base():
    """通过子进程调用 lightrag_api_zhaobiao.py 获取目录"""
    query = get_catalog_prompt()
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



def tiaokuai():
    return [
        {'条款号': '3.1.1（1）', '要求': '投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        {'条款号': '3.1.1（2）', '要求': '设计费用清单必须按招标文件规定格式完整提供。'},
        {'条款号': '3.1.1（3）', '要求': '法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。'},
        # {'条款号': '3.1.1（4）', '要求': '法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        # {'条款号': '3.1.1（7）', '要求': '投标人概况必须按招标文件规定格式完整提供。'},
        # {'条款号': '3.1.1（8）', '要求': '投标人近年财务状况表必须提供。'},
        # {'条款号': '3.1.1（9）', '要求': '投标人类似业绩必须按招标文件规定格式完整提供。'},
        # {'条款号': '3.1.1（10）', '要求': '投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。'},
        # {'条款号': '3.1.1（11）', '要求': '项目负责人必须按招标文件规定格式完整提供。'},
        # {'条款号': '3.1.1（13）', '要求': '其他人员汇总表必须按招标文件规定格式完整提供。'},
        # {'条款号': '3.1.1（14）', '要求': '设计质量、进度、后期服务保证措施必须提供。'},
        # {'条款号': '3.1.1（15）', '要求': '投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。'},
        # {'条款号': '3.1.1（16）', '要求': '设计方案必须提供。'},
        # {'条款号': '3.2.4', '要求': '投标报价不得高于最高投标限价3000000.0元。'},
        # {'条款号': '3.4.2', '要求': '投标人缴纳的投标保证金满足35000.00元。'},
        # {'条款号': '3.4.3', '要求': '设计服务期限必须满足招标文件要求。'},
        # {'条款号': '3.4.4', '要求': '投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。'},
        #
        # {'条款号': '商务标-1', '要求': '投标人概况'},
        # {'条款号': '商务标-2', '要求': '投标人类似业绩'},
        # {'条款号': '商务标-3', '要求': '项目负责人'},
        # {'条款号': '商务标-4', '要求': '项目负责人类似业绩'},
        # {'条款号': '商务标-5', '要求': '其他人员汇总表中有结构、电气、设备、给排水、绿化、园建等设计人员'},
        # {'条款号': '商务标-6', '要求': '设计质量、进度和后期服务保证措施'},
        # {'条款号': '商务标-7', '要求': '投标人类似业绩表中至少提供3项业绩'},
        # {'条款号': '商务标-8', '要求': '依据项目负责人的执业年限，执业年限10年以上的得10分（以获得注册建筑师证书年限为准）'},


        # {'条款号': '技术标-1', '要求': '设计方案构思'},
        # {'条款号': '技术标-2', '要求': '总平面规划'},
        # {'条款号': '技术标-3', '要求': '使用功能'},
        # {'条款号': '技术标-4', '要求': '设计方案经济性'},
        # {'条款号': '技术标-5', '要求': '结构设计'},
        # {'条款号': '技术标-6', '要求': '电气、给排水等专项设计'},
        # {'条款号': '技术标-7', '要求': '现场服务方案'}
    ]

from test1 import extract_candidate_sections, pick_best_with_llm, clean_text_keep_subtitles, simplify_with_llm, merge_qualification_section


def zige_shengcha1(file_path):

    # file_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"  # 或者 docx
    # print('file_path==============', file_path)
    # print("file_path==============", {k: v[:100] for k, v in file_path.items()})  # 截断内容以便调试
    from utils import read_docx
    from test1 import read_file

    if not file_path:
        raise ValueError("file_path 不能为空")
    # 分别分析文件
    print('++++++++++++++++++++++')
    if file_path.lower().endswith(".docx"):
        results_docx = read_docx(file_path)
        candidates = extract_candidate_sections(results_docx)
        print('candidates===============')
    else:
        print('======================pdf')
        results_pdf = read_file(file_path)
        candidates = extract_candidate_sections(results_pdf)
    print('candidates--------------------', candidates)

    if not candidates:
        print("没有找到【资格审查资料】候选段落。")
        res = tiaokuai()
        return res
    else:
        best_section = pick_best_with_llm(candidates)
        print("---- 最佳正文段落 ----")
        print(best_section)

        cleaned = clean_text_keep_subtitles(best_section)
        print("---- 预清洗结果 ----")
        print(cleaned)

        simplified = simplify_with_llm(cleaned)
        print("---- 最终简化结果 ----")
        print(simplified)


        original = tiaokuai()
        # 假设 simplified 是最终简化后的正文
        merged = merge_qualification_section(original, simplified)

        # # 输出检查
        # for item in merged:
        #     print(item)
        return merged



def zige_shengcha(file_path):
    from utils import read_docx
    from test1 import read_file

    if not file_path:
        print("file_path 为空，直接返回空模板。")
        return tiaokuai()

    print("正在分析文件:", file_path)

    # 读取文件内容
    if file_path.lower().endswith(".docx"):
        content = read_docx(file_path)
    elif file_path.lower().endswith(".pdf"):
        content = read_file(file_path)
    else:
        print("不支持的文件格式:", file_path)
        return tiaokuai()

    candidates = extract_candidate_sections(content)
    print("候选段落:", candidates)

    if not candidates:
        print("没有找到【资格审查资料】候选段落，直接返回空模板。")
        return tiaokuai()

    # 选最佳正文段落
    best_section = pick_best_with_llm(candidates)
    cleaned = clean_text_keep_subtitles(best_section)
    simplified = simplify_with_llm(cleaned)

    original = tiaokuai()
    merged = merge_qualification_section(original, simplified)

    return merged