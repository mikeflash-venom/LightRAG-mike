from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import hashlib
from difflib import SequenceMatcher
import re

# def read_docx(file_path):
#     """读取 Word 文件，返回全文本"""
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#         elif isinstance(block, Table):
#             for row in block.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(
#                         p.text.strip() for p in cell.paragraphs if p.text.strip()
#                     )
#                     if cell_text:
#                         row_text.append(cell_text)
#                 if row_text:
#                     row_str = "\t".join(row_text)
#                     row_hash = hashlib.md5(row_str.encode("utf-8", errors="ignore")).hexdigest()
#                     if row_hash not in seen_hashes:
#                         seen_hashes.add(row_hash)
#                         full_text.append(row_str)
#     print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
#     print("all_tables===========", [row for table in doc.tables for row in table.rows][:10])
#     return "\n".join(full_text)


# def read_docx(file_path):
#     """读取 Word 文件，返回全文本，保留表格结构"""
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#         elif isinstance(block, Table):
#             table_text = []
#             for row in block.rows:
#                 row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
#                 if row_text:
#                     table_text.append(" | ".join(row_text))
#             if table_text:
#                 table_str = "\n".join(table_text)
#                 table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
#                 if table_hash not in seen_hashes:
#                     seen_hashes.add(table_hash)
#                     full_text.append(table_str)
#     print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
#     print("all_tables===========", [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows][:10])
#     return "\n".join(full_text)


def read_docx(file_path):
    """读取 Word 文件，返回全文本，保留表格结构"""
    doc = Document(file_path)
    full_text = []
    seen_hashes = set()

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para_text = block.text.strip()
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)
        elif isinstance(block, Table):
            table_text = ["=== 表格开始 ==="]
            # 提取表格前的标题作为上下文
            prev_para = None
            for element in doc.element.body:
                if isinstance(element, CT_P):
                    prev_para = Paragraph(element, doc).text.strip()
                if element is block._element:
                    break
            if prev_para:
                table_text.append(f"表格标题: {prev_para}")
            # 提取表格内容，保留所有单元格
            for row_idx, row in enumerate(block.rows):
                row_text = []
                for cell in row.cells:
                    # 合并单元格内的所有段落
                    cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                    cell_text = re.sub(r'\s+', ' ', cell_text).strip()  # 清理多余空格
                    row_text.append(cell_text if cell_text else "[空]")
                table_text.append(" | ".join(row_text))
            table_text.append("=== 表格结束 ===")
            if len(table_text) > 2:
                table_str = "\n".join(table_text)
                table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
                if table_hash not in seen_hashes:
                    seen_hashes.add(table_hash)
                    full_text.append(table_str)
    print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
    print("all_tables===========", [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows][:10])
    return "\n".join(full_text)




def iter_block_items(parent):
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)



def is_effective_content(text):
    """判断章节内容是否有效（非空）"""
    if not text or len(text.strip()) == 0:
        return False
    cleaned = re.sub(r'\s+', '', text)
    cleaned = cleaned.replace("无", "").replace("空白", "").replace("见网站", "")
    if len(cleaned.strip()) == 0:
        return False
    if re.fullmatch(r"[\|\-─\+、，。：:.【】\[\]（）()0-9a-zA-Z]*", cleaned):
        return False
    return True

def is_similar(a, b, threshold=0.7):
    """模糊相似度判断"""
    return SequenceMatcher(None, a, b).ratio() >= threshold

def normalize_title(title):
    """清理标题，去掉容易波动的词"""
    return re.sub(r"(表|情况|设计)", "", title)

def split_by_catalog(text, catalog):
    sections = {}
    missing_sections = []
    empty_sections = []

    potential_titles = [line.strip() for line in text.splitlines() if line.strip()]

    for i, title in enumerate(catalog):
        clean_title = re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', title).strip()
        clean_title = re.sub(r'\s+', '', clean_title)

        matched_title = None
        matched_content = None
        for line in potential_titles:
            line_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', line))
            if clean_title in line_clean or SequenceMatcher(None, clean_title, line_clean).ratio() >= 0.7:
                matched_title = line
                start = text.find(matched_title)
                if i + 1 < len(catalog):
                    next_title = re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', catalog[i + 1]).strip()
                    next_title = re.sub(r'\s+', '', next_title)
                    next_pos = len(text)
                    for line2 in potential_titles:
                        line2_clean = re.sub(r'\s+', '', re.sub(r'^\d+[.\、]?\s*|\s*[：:]\s*|\s*\(.*\)$', '', line2))
                        if line2_clean != line_clean and (next_title in line2_clean or SequenceMatcher(None, next_title, line2_clean).ratio() >= 0.7):
                            next_pos = text.find(line2, start + 1)
                            break
                else:
                    next_pos = len(text)
                matched_content = text[start:next_pos].strip()
                break

        if matched_content:
            sections[clean_title] = matched_content
            if not is_effective_content(matched_content):
                empty_sections.append(clean_title)
        else:
            missing_sections.append(clean_title)

    return sections, missing_sections, empty_sections

def extract_bid_amount(text):
    """从文本中提取投标总报价"""
    pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
    match = re.search(pattern, text)
    return float(match.group(1).replace(",", "")) if match else None