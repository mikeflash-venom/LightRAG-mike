from docx import Document
import re

def extract_notes_by_headings(docx_path, chapter_structure):
    """根据目录小标题分解投标文件内容"""
    try:
        doc = Document(docx_path)
        print(f"段落数: {len(doc.paragraphs)}")
        for i, para in enumerate(doc.paragraphs):
            print(f"段落 {i}: {para.text.strip()}")
    except Exception as e:
        print(f"❌ 错误：无法读取文件 {docx_path}, 错误: {e}")
        return {}
    notes_by_section = {}
    current_title = None
    current_lines = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        # 匹配目录小标题
        title_match = next((title for title in chapter_structure if text.startswith(title.split('.')[0])), None)
        if title_match:
            if current_title and current_lines:
                notes_by_section[current_title] = "\n".join(current_lines)
            current_title = title_match
            current_lines = [text]
        else:
            current_lines.append(text)
    if current_title and current_lines:
        notes_by_section[current_title] = "\n".join(current_lines)
    print(f"提取结果: {notes_by_section}")
    return notes_by_section