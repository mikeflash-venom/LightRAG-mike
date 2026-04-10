from openai import OpenAI
import re
from PyPDF2 import PdfReader

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)


def extract_candidate_sections(pdf_path, section_title="资格审查资料", skip_first_pages=0):
    text = ""
    reader = PdfReader(pdf_path)
    for page_num, page in enumerate(reader.pages, start=1):
        if page_num <= skip_first_pages:
            continue
        if page.extract_text():
            text += page.extract_text() + "\n"

    # 把所有候选段落都提取出来
    pattern = re.compile(
        rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
        re.S
    )
    matches = pattern.findall(text)

    # 去掉明显是目录的
    clean_matches = [m.strip() for m in matches if not re.search(r"\.{3,}\s*\d+", m)]
    return clean_matches


def pick_best_with_llm(candidates):
    # 先拼接候选段落文本
    candidate_text = ""
    for i, c in enumerate(candidates, start=1):
        candidate_text += f"\n---- 候选{i} ----\n{c}\n"

    prompt = f"""
以下是从 PDF 中提取的几个名为“资格审查资料”的候选段落，
请你判断哪一个是**真正的正文部分**（不是目录，不是简短的缴纳说明），
并只输出那一个段落的完整内容。

候选段落如下：
{candidate_text}
"""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "你是一个擅长文档解析的智能助手。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    return resp.choices[0].message.content.strip()


import re

def clean_pdf_noise(text: str) -> str:
    # 去掉 “数字 + 项目名称” 这种行（比如页码+项目名）
    text = re.sub(r'^\s*\d+\s*[\u4e00-\u9fff].*$', '', text, flags=re.M)
    # 去掉孤立的页码（只有数字的行）
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.M)
    return text.strip()


def clean_pdf_noise(text: str) -> str:
    # 1. 去掉 “数字 + 项目名称” 这种行（比如页码+项目名）
    text = re.sub(r'^\s*\d+\s*[\u4e00-\u9fff].*$', '', text, flags=re.M)
    # 2. 去掉孤立的页码（只有数字的行）
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.M)
    # 3. 去掉条款号引用（如 "第 1.4款规定的", "第 3.5.1项规定的"）
    text = re.sub(r'本章第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
    text = re.sub(r'第\s*\d+(\.\d+)*[条款项]\s*规定的?', '', text)
    # 4. 去掉“须知前附表规定”这类过度引用
    text = re.sub(r'须知前附表规定的?', '', text)
    # 5. 多余空格清理
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def simplify_with_llm(text: str) -> str:
    prompt = f"""
请帮我简化以下内容，要求：
1. 删除条款号、编号（如 “3.5.1”、“第 1.4款规定的” 等）。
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




if __name__ == "__main__":
    pdf_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"
    candidates = extract_candidate_sections(pdf_path)

    if not candidates:
        print("没有找到【资格审查资料】候选段落。")
    else:
        best_section = pick_best_with_llm(candidates)
        print("---- 最佳正文段落 ----")
        print(best_section)
        res = clean_pdf_noise(best_section)
        print("---- 预清洗结果 ----")
        print(res)

        simplified = simplify_with_llm(res)
        print("---- 最终简化结果 ----")
        print(simplified)


