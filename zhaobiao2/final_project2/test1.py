# from openai import OpenAI
# import re
# from PyPDF2 import PdfReader
#
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
#
# def extract_candidate_sections(pdf_path, section_title="资格审查资料", skip_first_pages=0):
#     text = ""
#     reader = PdfReader(pdf_path)
#     for page_num, page in enumerate(reader.pages, start=1):
#         if page_num <= skip_first_pages:
#             continue
#         if page.extract_text():
#             text += page.extract_text() + "\n"
#
#     # 把所有候选段落都提取出来
#     pattern = re.compile(
#         rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
#         re.S
#     )
#     matches = pattern.findall(text)
#
#     # 去掉明显是目录的
#     clean_matches = [m.strip() for m in matches if not re.search(r"\.{3,}\s*\d+", m)]
#     return clean_matches
#
#
# def pick_best_with_llm(candidates):
#     # 先拼接候选段落文本
#     candidate_text = ""
#     for i, c in enumerate(candidates, start=1):
#         candidate_text += f"\n---- 候选{i} ----\n{c}\n"
#
#     prompt = f"""
# 以下是从 PDF 中提取的几个名为“资格审查资料”的候选段落，
# 请你判断哪一个是**真正的正文部分**（不是目录，不是简短的缴纳说明），
# 并只输出那一个段落的完整内容。
#
# 候选段落如下：
# {candidate_text}
# """
#
#     resp = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "你是一个擅长文档解析的智能助手。"},
#             {"role": "user", "content": prompt}
#         ],
#         temperature=0
#     )
#     return resp.choices[0].message.content.strip()
#
#
# import re
#
# def clean_pdf_noise(text: str) -> str:
#     # 去掉 “数字 + 项目名称” 这种行（比如页码+项目名）
#     text = re.sub(r'^\s*\d+\s*[\u4e00-\u9fff].*$', '', text, flags=re.M)
#     # 去掉孤立的页码（只有数字的行）
#     text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.M)
#     return text.strip()
#
#
# def clean_pdf_noise(text: str) -> str:
#     # 1. 去掉 “数字 + 项目名称” 这种行（比如页码+项目名）
#     text = re.sub(r'^\s*\d+\s*[\u4e00-\u9fff].*$', '', text, flags=re.M)
#     # 2. 去掉孤立的页码（只有数字的行）
#     text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.M)
#     # 3. 去掉条款号引用（如 "第 1.4款规定的", "第 3.5.1项规定的"）
#     text = re.sub(r'本章第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
#     text = re.sub(r'第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
#     # 4. 去掉“须知前附表规定”这类过度引用
#     text = re.sub(r'须知前附表规定的?', '', text)
#     # 5. 多余空格清理
#     text = re.sub(r'\s+', ' ', text).strip()
#     return text
#
#
# def simplify_with_llm(text: str) -> str:
#     prompt = f"""
# 请帮我简化以下内容，要求：
# 1. 删除条款号、编号（如 “3.5.1”、“第 1.4款规定的” 等）。
# 2. **保留小标题编号**（如 3.5.1、3.5.2）。
# 3. 保留主要要求和关键信息。
# 4. 不要改变原意。
#
# 内容如下：
# {text}
# """
#     resp = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "你是一个擅长文本简化的助手。"},
#             {"role": "user", "content": prompt}
#         ],
#         temperature=0
#     )
#     return resp.choices[0].message.content.strip()
#
#
#
#
# if __name__ == "__main__":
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
#



from openai import OpenAI
import re
from PyPDF2 import PdfReader
from docx import Document  # pip install python-docx
import os

from config_loader import get_openai_client

# 从配置文件读取 OpenAI 客户端配置
client = get_openai_client()

# -----------------------------------------
# 读取 PDF 或 Word
# -----------------------------------------
def read_file(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    if ext == ".pdf":
        reader = PdfReader(file_path)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    elif ext in [".docx", ".doc"]:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    else:
        raise ValueError("不支持的文件格式")
    return text

# -----------------------------------------
# 提取候选段落
# -----------------------------------------
def extract_candidate_sections(file_path, section_title="资格审查资料", skip_first_pages=0):

    # text = read_file(file_path)

    # 用正则提取章节
    pattern = re.compile(
        rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
        re.S
    )
    matches = pattern.findall(file_path)

    # 去掉目录页特征（点号+页码）
    clean_matches = [m.strip() for m in matches if not re.search(r"\.{3,}\s*\d+", m)]
    return clean_matches

# -----------------------------------------
# LLM 选出最佳正文
# 以下是从文档中提取的“资格审查资料”候选段落，请判断哪一个是正文（不是目录或简短说明），
# 并只输出那一段完整内容。

# 1. 如果某段只是标题、编号、或简短说明（没有具体说明资格审查资料的内容和要求），不要选它。
# 2. 如果存在包含“投标人需提交的资料、要求、条件”之类的详细内容的段落，把它选出来。
# 3. 如果所有候选都不是正文，请输出“无正文”。
# -----------------------------------------
def pick_best_with_llm(candidates):
    candidate_text = ""
    for i, c in enumerate(candidates, start=1):
        candidate_text += f"\n---- 候选{i} ----\n{c}\n"

    prompt = f"""
以下是从文档中提取的“资格审查资料”候选段落。

请严格按以下规则判断：

1. 如果某段只是标题、编号、或总说明（比如“3.5 资格审查资料（适用于未进行资格预审的）...”之类的），不要选它。
2. 只保留具体的小标题条款内容（比如“3.5.1”、“3.5.2”或类似形式的条款），这些段落包含投标人需提交的资料、要求、条件等详细内容。
3. 如果所有候选都不是正文或条款内容，请输出“无正文”。

候选段落如下：
{candidate_text}
"""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "你是擅长文档解析的助手。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    return resp.choices[0].message.content.strip()

# -----------------------------------------
# 清理页码、项目名、条款号引用
# -----------------------------------------
def clean_text_keep_subtitles(text: str) -> str:
    # 去掉页码+项目名
    text = re.sub(r'^\s*\d+\s*[\u4e00-\u9fff].*$', '', text, flags=re.M)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.M)

    # 去掉条款号引用，但保留小节编号 3.5.1
    text = re.sub(r'本章第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
    text = re.sub(r'第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
    text = re.sub(r'须知前附表规定的?', '', text)

    # 多余空格
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# -----------------------------------------
# LLM 简化文本
# -----------------------------------------
def simplify_with_llm(text: str) -> str:
    prompt = f"""
请帮我简化以下内容，要求：
1. 删除条款号、编号引用（如 “第 1.4.1 项规定的”等）。
2. **保留小标题编号**（如 3.5.1、3.5.2）。
3. 保留主要要求和关键信息。
4. 不要改变原意。

内容如下：
{text}
"""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "你是一个擅长文本简化的助手。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    return resp.choices[0].message.content.strip()




def remove_half_chinese_quotes(text: str) -> str:
    """
    去掉开头或行首多余的中文引号 “
    """
    # 去掉每行开头的 “，保留正文
    text = re.sub(r'^“+', '', text, flags=re.M)
    # 去掉每行结尾孤立的 ”，如果需要
    text = re.sub(r'”+$', '', text, flags=re.M)
    return text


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


def merge_qualification_section(original_list, simplified_text):
    """
    original_list: tiaokuai() 原来的列表
    simplified_text: 最终简化的文本
    """
    new_items = []

    # 按小标题拆分，比如 3.5 3.5.1 3.5.2 ...
    pattern = re.compile(r'^(3\.5(?:\.\d+)*)\s*(.*)', re.M)
    matches = pattern.findall(simplified_text)

    for clause, content in matches:
        content = content.strip()
        if content:  # 非空才加入
            new_items.append({'条款号': clause, '要求': content})

    # 合并原列表和新的资格审查资料
    merged_list = original_list + new_items
    return merged_list




# -----------------------------------------
# 主流程
# -----------------------------------------
from utils import read_docx

if __name__ == "__main__":
    # file_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"  # 或者 docx
    file_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-2政采云\\（终）0702政府采购公开招标文件（电子标）-新疆大学喀什校区1号、2号学生宿舍楼建设项目施工图设计(1)(1)(3).docx"  # 或者 docx

    results_docx = read_docx(file_path)
    print('results_docx=========', results_docx)


    candidates = extract_candidate_sections(file_path)
    print('candidates***************', candidates)

    if not candidates:
        print("没有找到【资格审查资料】候选段落。")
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
        print('merged=====', merged)

        # 输出检查
        # for item in merged:
        #     print(item)

