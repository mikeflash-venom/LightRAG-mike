# import re
# from PyPDF2 import PdfReader
#
# def extract_section(pdf_path, keyword="资格审查资料"):
#     chapter_pattern = re.compile(r"(第[一二三四五六七八九十0-9]+章.*)")
#     section_pattern = re.compile(r"^\d+(\.\d+)*\s+.*")
#
#     reader = PdfReader(pdf_path)
#     full_text = ""
#     for page in reader.pages:
#         text = page.extract_text()
#         if text:
#             full_text += "\n" + text
#
#     lines = full_text.splitlines()
#
#     result = []
#     capture = False
#
#     for line in lines:
#         clean_line = line.strip()
#         if not clean_line:
#             continue
#
#         # 大标题
#         if chapter_pattern.match(clean_line):
#             if capture:
#                 break
#             continue
#
#         # 小标题
#         if section_pattern.match(clean_line):
#             if keyword in clean_line:
#                 capture = True
#                 result.append(clean_line)
#                 continue
#             elif capture:
#                 break
#
#         if capture:
#             result.append(clean_line)
#
#     return "\n".join(result) if result else None
#
#
# if __name__ == "__main__":
#     pdf_file = "F:\\Ubuntu\\招标\zhao\\new_project\\916-1\\招标文件.pdf"
#     section_text = extract_section(pdf_file)
#
#     if section_text:
#         print("找到并提取的内容：\n")
#         print(section_text)
#     else:
#         print("未找到《资格审查资料》章节/小节。")
#
#




# import re
# from PyPDF2 import PdfReader
#
# def extract_section(pdf_path, keyword="资格审查资料"):
#     # 章节标题模式（支持数字标题、中文编号、括号编号）
#     chapter_pattern = re.compile(r"(第[一二三四五六七八九十0-9]+章.*)")
#     section_pattern = re.compile(r"^(\d+(\.\d+)*\s+.*|[(（][一二三四五六七八九十0-9]+[)）]\s+.*|[一二三四五六七八九十]+\、.*)")
#
#     reader = PdfReader(pdf_path)
#     full_text = ""
#     for page in reader.pages:
#         text = page.extract_text()
#         if text:
#             full_text += "\n" + text
#
#     lines = full_text.splitlines()
#     result, capture = [], False
#
#     for line in lines:
#         clean_line = line.strip()
#         if not clean_line:
#             continue
#
#         # 跳过目录格式
#         if re.search(r"\.{2,}\s*\d+$", clean_line):
#             continue
#
#         # 大标题
#         if chapter_pattern.match(clean_line):
#             if capture:
#                 break
#             continue
#
#         # 小标题 / 子标题
#         if section_pattern.match(clean_line):
#             if keyword in clean_line:
#                 capture = True
#                 result.append(clean_line)
#                 continue
#             elif capture:
#                 break  # 遇到下一个标题 → 截断
#
#         # 正文
#         if capture:
#             result.append(clean_line)
#
#     return "\n".join(result) if result else None
#
#
# if __name__ == "__main__":
#     pdf_file = "F:\\Ubuntu\\招标\zhao\\new_project\\916-1\\招标文件.pdf"
#     section_text = extract_section(pdf_file)
#
#     if section_text:
#         print("找到并提取的内容：\n")
#         print(section_text)
#     else:
#         print("未找到《资格审查资料》章节/小节。")


# import fitz  # PyMuPDF
# import re
#
# def extract_section(pdf_path, keyword="资格审查资料"):
#     # 定义标题正则（章节号、小节号、中文编号）
#     chapter_pattern = re.compile(r"(第[一二三四五六七八九十0-9]+章.*)")
#     section_pattern = re.compile(
#         r"^(\d+(\.\d+)*\s+.*"        # 3.5 xxx
#         r"|[(（][一二三四五六七八九十0-9]+[)）]\s+.*"  # （一）xxx
#         r"|[一二三四五六七八九十]+\、.*)"             # 一、xxx
#     )
#
#     doc = fitz.open(pdf_path)
#
#     full_text = ""
#     for page in doc:
#         text = page.get_text("text")  # 按阅读顺序提取
#         if text:
#             full_text += "\n" + text
#
#     lines = full_text.splitlines()
#
#     result, capture = [], False
#
#     for line in lines:
#         clean_line = line.strip()
#         if not clean_line:
#             continue
#
#         # 跳过目录页（带 "..." 和页码的行）
#         if re.search(r"\.{2,}\s*\d+$", clean_line):
#             continue
#
#         # 匹配大标题
#         if chapter_pattern.match(clean_line):
#             if capture:  # 已经开始提取，遇到新章 → 停止
#                 break
#             continue
#
#         # 匹配小标题 / 子标题
#         if section_pattern.match(clean_line):
#             if keyword in clean_line:
#                 capture = True
#                 result.append(clean_line)
#                 continue
#             elif capture:  # 已经开始提取，遇到下一个标题 → 停止
#                 break
#
#         # 如果正在提取正文
#         if capture:
#             result.append(clean_line)
#
#     return "\n".join(result) if result else None
#
#
# if __name__ == "__main__":
#     pdf_file = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"  # 换成你的 PDF 路径
#     section_text = extract_section(pdf_file, keyword="资格审查资料")
#
#     if section_text:
#         print("找到并提取的内容：\n")
#         print(section_text)
#     else:
#         print("未找到《资格审查资料》章节/小节。")


# import re
# from PyPDF2 import PdfReader
#
#
# def extract_section_from_pdf(pdf_path, section_title="资格审查资料"):
#     text = ""
#     # 读取 PDF 全文
#     reader = PdfReader(pdf_path)
#     for page in reader.pages:
#         if page.extract_text():
#             text += page.extract_text() + "\n"
#
#     # 用正则匹配标题到下一个标题之间的内容
#     pattern = re.compile(
#         rf"{section_title}.*?(?=\n\S{{2,}}资料|\n\S{{2,}}要求|\n\S{{2,}}文件|\Z)",
#         re.S
#     )
#
#     matches = pattern.findall(text)
#     return matches
#
#
# if __name__ == "__main__":
#     pdf_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"
#     results = extract_section_from_pdf(pdf_path)
#
#     if results:
#         for i, section in enumerate(results, 1):
#             print(f"---- 第 {i} 个匹配 ----")
#             print(section.strip())
#             print("\n")
#     else:
#         print("没有找到相关内容。")




# import re
# from PyPDF2 import PdfReader
#
#
#
# def extract_section_from_pdf(pdf_path, section_title="资格审查资料"):
#     text = ""
#     reader = PdfReader(pdf_path)
#     for page_num, page in enumerate(reader.pages, start=1):
#         if page.extract_text():
#             text += page.extract_text() + "\n"
#
#     # 用正则：从 "3.5 资格审查资料..." 开始，到下一个 "3.6 " 或 "第4章" 或文末
#     pattern = re.compile(
#         rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
#         re.S
#     )
#     matches = pattern.findall(text)
#
#     return matches
#
# if __name__ == "__main__":
#     pdf_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"
#     results = extract_section_from_pdf(pdf_path)
#
#     if results:
#         for i, section in enumerate(results, 1):
#             print(f"---- 资格审查资料（完整匹配{i}） ----")
#             print(section.strip())
#             print("\n")
#     else:
#         print("没有找到【资格审查资料】这一节。")


import re
from PyPDF2 import PdfReader
from openai import OpenAI
from config_loader import get_openai_client

# 从配置文件读取 OpenAI 客户端配置
client = get_openai_client()


def extract_section_from_pdf1(pdf_path, section_title="资格审查资料", skip_first_pages=0):
    text = ""
    reader = PdfReader(pdf_path)
    for page_num, page in enumerate(reader.pages, start=1):
        if page_num <= skip_first_pages:
            continue  # 跳过目录页
        if page.extract_text():
            text += page.extract_text() + "\n"

    # 正则：章节编号 + 标题
    pattern = re.compile(
        rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
        re.S
    )
    matches = pattern.findall(text)

    # 过滤掉像目录页那种“点号+页码”行
    clean_matches = []
    for m in matches:
        if not re.search(r"\.{3,}\s*\d+", m):  # 这一段里没有连续点号 + 数字
            clean_matches.append(m.strip())

    return clean_matches



def extract_best_section_from_pdf(pdf_path, section_title="资格审查资料", skip_first_pages=0):
    import re
    from PyPDF2 import PdfReader

    text = ""
    reader = PdfReader(pdf_path)
    for page_num, page in enumerate(reader.pages, start=1):
        if page_num <= skip_first_pages:
            continue
        if page.extract_text():
            text += page.extract_text() + f"\n<<<PAGE {page_num}>>>\n"

    pattern = re.compile(
        rf"(\d+\.\d+\s*{section_title}.*?)(?=\n\d+\.\d+\s|\n第.+章|\Z)",
        re.S
    )
    matches = pattern.findall(text)

    clean_matches = []
    for m in matches:
        if not re.search(r"\.{3,}\s*\d+", m):
            clean_matches.append(m.strip())

    if not clean_matches:
        return None

    # 选出最长的那个
    best = max(clean_matches, key=len)

    # 尝试找页码
    page_match = re.search(r"<<<PAGE (\d+)>>>", best)
    page_num = int(page_match.group(1)) if page_match else -1

    return best, len(best), page_num



# 调用大模型整理结果
def process_with_llm(text):
    prompt = f"""
        你是一名智能助手，请将下面的“资格审查资料”内容进行结构化整理：
        1. 按 3.5.1, 3.5.2 ... 的小标题拆分。
        2. 每个小标题输出一个 JSON 字段。
        3. JSON 中保留关键要求，但去掉赘述。
        
        文本如下：
        {text}
        """

    response = client.chat.completions.create(
        model="gpt-4o-mini",  # 你可以换成支持的模型
        messages=[
            {"role": "system", "content": "你是一个擅长投标文件处理的AI助手。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    pdf_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde\\招标文件.pdf"
    # 假设正文从第20页开始
    results = extract_best_section_from_pdf(pdf_path, skip_first_pages=19)

    # if results:
    #     for i, section in enumerate(results, 1):
    #         print(f"---- 资格审查资料（正文匹配{i}） ----")
    #         print(section)
    #         print("\n")
    # else:
    #     print("没有找到【资格审查资料】正文内容。")

    # if not results:
    #     print("没有找到【资格审查资料】正文内容。")
    # else:
    #     for idx, sec in enumerate(results, start=1):
    #         print(f"---- 资格审查资料（正文匹配{idx}） ----")
    #         print(sec)
    #         print("\n--- 调用大模型整理结果 ---")
    #         structured = process_with_llm(sec)
    #         print(structured)
    if not results:
        print("没有找到【资格审查资料】正文内容。")
    else:
        content, length, page_num = results
        print(f"---- 最佳匹配（位于第 {page_num} 页，长度 {length}） ----")
        print(content)

        print("\n--- 调用大模型整理结果 ---")
        structured = process_with_llm(content)
        print(structured)




