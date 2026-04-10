# import os
# import re
# from docx import Document
# from docx.oxml.table import CT_Tbl
# from docx.oxml.text.paragraph import CT_P
# from docx.table import Table
# from docx.text.paragraph import Paragraph
# from docx.shared import Inches
# from openai import OpenAI
# from PIL import Image
# import io
# import hashlib
#
# # 初始化 OpenAI 客户端（可选，用于标题清理）
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.wlai.vip/v1"
# )
#
#
# def sanitize_filename(filename):
#     """清理文件名，移除无效字符并限制长度"""
#     invalid_chars = r'[<>:"/\\|?*]'
#     filename = re.sub(invalid_chars, '', filename)
#     filename = filename.replace(' ', '_').replace('**', '')
#     filename = filename[:100]
#     return filename if filename else "unnamed_section"
#
#
# def validate_section_title(title):
#     """使用 OpenAI API 清理标题（可选）"""
#     try:
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "system",
#                     "content": (
#                         "你是一个文档分析助手。请清理给定的标题，去除无关描述、括号内容或多余修饰，"
#                         "返回简洁的标题文本。如果标题无效，返回 None。"
#                     )
#                 },
#                 {
#                     "role": "user",
#                     "content": f"标题：{title}\n返回清理后的标题或 None。"
#                 }
#             ],
#             max_tokens=50
#         )
#         cleaned_title = response.choices[0].message.content.strip()
#         return cleaned_title if cleaned_title != "None" else None
#     except Exception as e:
#         print(f"API 清理标题失败: {e}")
#         return title
#
#
# def extract_images_from_paragraph(paragraph, doc):
#     """从段落中提取图片数据"""
#     images = []
#     for run in paragraph.runs:
#         for element in run._element:
#             if element.tag.endswith('}drawing'):
#                 blip = element.find('.//a:blip',
#                                     namespaces={'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'})
#                 if blip is not None:
#                     image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                     image_part = doc.part.related_parts[image_rid]
#                     images.append(image_part.blob)
#     return images
#
#
# def iter_block_items(parent):
#     """迭代 Word 文档中的段落和表格"""
#     parent_elm = parent.element.body
#     for child in parent_elm.iterchildren():
#         if isinstance(child, CT_P):
#             yield Paragraph(child, parent)
#         elif isinstance(child, CT_Tbl):
#             yield Table(child, parent)
#
#
# def extract_catalog_from_docx(doc):
#     """从 Word 文档中提取目录标题"""
#     catalog = []
#     found_catalog = False
#
#     for paragraph in doc.paragraphs:
#         text = paragraph.text.strip()
#         style = paragraph.style.name
#
#         # 检查目录部分
#         if text.lower() in ['目录', 'table of contents'] or '目录' in text.lower():
#             found_catalog = True
#             continue
#
#         # 收集目录标题
#         if found_catalog and text:
#             if style.startswith('Heading') or not style.startswith('Normal'):
#                 break
#             catalog.append(text)
#
#         # 备用：提取“标题 1”样式的段落
#         if style == 'Heading 1' and text and text not in catalog:
#             catalog.append(text)
#
#     # 如果没有目录列表，提取所有“标题 1”样式
#     if not catalog:
#         for paragraph in doc.paragraphs:
#             if paragraph.style.name == 'Heading 1' and paragraph.text.strip():
#                 catalog.append(paragraph.text.strip())
#
#     # 可选：清理标题
#     cleaned_catalog = []
#     for title in catalog:
#         cleaned_title = validate_section_title(title) if title else None
#         cleaned_catalog.append(cleaned_title or title)
#
#     return cleaned_catalog
#
#
# def split_docx_by_catalog(temp_path_docx):
#     """按文档中的目录分块并保存为单独文件"""
#     # 确保输出目录存在
#     # output_dir = os.path.dirname(temp_path_docx)
#     # if not os.path.exists(output_dir):
#     #     os.makedirs(output_dir)
#
#     # 读取 Word 文档
#     doc = Document(temp_path_docx)
#
#     # 提取目录
#     catalog = extract_catalog_from_docx(doc)
#     if not catalog:
#         print("未找到目录标题，退出")
#         return {}
#
#     print(f"提取的目录标题: {catalog}")
#
#     # 分块
#     sections = {}
#     current_section = None
#     current_content = []
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             text = block.text.strip()
#             if text:
#                 # 检查是否为目录标题
#                 cleaned_text = validate_section_title(text) if text else text
#                 if cleaned_text in catalog or text in catalog or block.style.name == 'Heading 1':
#                     if current_section:
#                         sections[current_section] = current_content
#                         current_content = []
#                     current_section = cleaned_text or text
#                 current_content.append(('text', block))
#                 # 提取图片
#                 images = extract_images_from_paragraph(block, doc)
#                 for image in images:
#                     current_content.append(('image', image))
#         elif isinstance(block, Table):
#             table_text = ["=== 表格开始 ==="]
#             prev_para = None
#             for element in doc.element.body:
#                 if isinstance(element, CT_P):
#                     prev_para = Paragraph(element, doc).text.strip()
#                 if element is block._element:
#                     break
#             if prev_para:
#                 table_text.append(f"表格标题: {prev_para}")
#             for row in block.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     cell_text = re.sub(r'\s+', ' ', cell_text).strip()
#                     row_text.append(cell_text if cell_text else "[空]")
#                 table_text.append(" | ".join(row_text))
#             table_text.append("=== 表格结束 ===")
#             current_content.append(('table', table_text))
#
#     # 保存最后一个分块
#     if current_section and current_content:
#         sections[current_section] = current_content
#
#     # 保存分块为 Word 文件
#     for section_title, content in sections.items():
#         new_doc = Document()
#         for item_type, item in content:
#             if item_type == 'text':
#                 new_doc.add_paragraph(item.text, style=item.style)
#             elif item_type == 'image':
#                 temp_image_path = "temp_image.jpg"
#                 with open(temp_image_path, "wb") as f:
#                     f.write(item)
#                 new_doc.add_picture(temp_image_path, width=Inches(3.0))
#                 os.remove(temp_image_path)
#             elif item_type == 'table':
#                 table_data = [line for line in item if not line.startswith('===') and not line.startswith('表格标题')]
#                 if table_data:
#                     num_cols = len(table_data[0].split(' | '))
#                     table = new_doc.add_table(rows=len(table_data), cols=num_cols)
#                     for i, row_data in enumerate(table_data):
#                         cells = table.rows[i].cells
#                         for j, cell_text in enumerate(row_data.split(' | ')):
#                             cells[j].text = cell_text
#         # 保存文件
#         sanitized_title = sanitize_filename(section_title)
#         output_dir = r"F:\Ubuntu\招标\zhao\zhaobiao_ocr"
#         output_path = os.path.join(output_dir, f"{sanitized_title}.docx")
#
#
#
#         try:
#             new_doc.save(output_path)
#             print(f"保存分块: {output_path}")
#         except Exception as e:
#             print(f"保存文件 {output_path} 失败: {e}")
#
#     return sections
#
#
# def main(temp_path_docx):
#     """主函数：从文档提取目录并分块保存"""
#     sections = split_docx_by_catalog(temp_path_docx)
#     return sections
#
#
# # 示例调用
# if __name__ == "__main__":
#     temp_path_docx = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy2.docx"
#     main(temp_path_docx)


import os
import re
import uuid
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.shared import Inches
from docx.oxml.ns import qn
from PIL import Image
import io
import hashlib


def sanitize_filename(filename):
    """清理文件名，移除无效字符、编号和括号"""
    filename = re.sub(r'\(\d+\)\s*', '', filename)  # 移除 (1), (2) 等
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    filename = re.sub(r'\s+', '_', filename.strip()).replace('**', '')
    filename = filename[:100]
    return filename if filename else "unnamed_section"


def extract_images_from_paragraph(paragraph, doc, image_dir):
    """从段落中提取图片并保存，返回超链接路径"""
    images = []
    for run in paragraph.runs:
        for element in run._element.iter():
            if element.tag.endswith('}blip'):
                image_rid = element.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                if image_rid and image_rid in doc.part.related_parts:
                    image_part = doc.part.related_parts[image_rid]
                    image_name = f"image_{uuid.uuid4()}.jpg"
                    image_path = os.path.join(image_dir, image_name)
                    try:
                        with open(image_path, "wb") as f:
                            f.write(image_part.blob)
                        images.append((image_name, image_path))
                        print(f"保存图片: {image_path} (段落: {paragraph.text[:50]}...)")
                    except Exception as e:
                        print(f"保存图片 {image_name} 失败: {e}")
    return images


def extract_images_from_table(table, doc, image_dir):
    """从表格中提取图片并保存，返回超链接路径"""
    images = []
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                cell_images = extract_images_from_paragraph(paragraph, doc, image_dir)
                images.extend(cell_images)
    return images


def add_hyperlink(paragraph, url, text):
    """在段落中添加超链接"""
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                          is_external=True)
    hyperlink = paragraph._element.add_r()
    rPr = hyperlink.add_rPr()
    rPr.add_hlinkClick().set(qn('r:id'), r_id)
    run = hyperlink.add_t(text)
    return hyperlink


def iter_block_items(parent):
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def extract_catalog_from_docx(doc):
    """从 Word 文档中提取目录标题"""
    catalog = []
    found_catalog = False

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        style = paragraph.style.name

        if text.lower() in ['目录', 'table of contents'] or '目录' in text.lower():
            found_catalog = True
            continue

        if found_catalog and text:
            if style.startswith('Heading') or not style.startswith('Normal'):
                break
            cleaned_text = re.sub(r'\(\d+\)\s*', '', text).strip()
            if cleaned_text and cleaned_text not in catalog:
                catalog.append(cleaned_text)

        if style == 'Heading 1' and text and text not in catalog:
            cleaned_text = re.sub(r'\(\d+\)\s*', '', text).strip()
            if cleaned_text and cleaned_text not in catalog:
                catalog.append(cleaned_text)

    if not catalog:
        for paragraph in doc.paragraphs:
            if paragraph.style.name == 'Heading 1' and paragraph.text.strip():
                cleaned_text = re.sub(r'\(\d+\)\s*', '', paragraph.text.strip()).strip()
                if cleaned_text and cleaned_text not in catalog:
                    catalog.append(cleaned_text)

    print(f"提取的目录标题: {catalog}")
    return catalog


def split_docx_by_catalog(temp_path_docx):
    """按文档中的目录分块，图片替换为超链接"""
    output_dir = r"F:\Ubuntu\招标\zhao\zhaobiao_ocr"
    image_dir = os.path.join(output_dir, "images")
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(image_dir, exist_ok=True)

    doc = Document(temp_path_docx)
    catalog = extract_catalog_from_docx(doc)
    if not catalog:
        print("未找到目录标题，退出")
        return {}

    sections = {}
    current_section = None
    current_content = []

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            cleaned_text = re.sub(r'\(\d+\)\s*', '', text).strip()
            if text:
                if cleaned_text in catalog or block.style.name == 'Heading 1':
                    if current_section:
                        print(
                            f"分块 {current_section} 包含 {len([item for item in current_content if item[0] == 'image'])} 个超链接")
                        sections[current_section] = current_content
                        current_content = []
                    current_section = cleaned_text
                current_content.append(('text', block))
                images = extract_images_from_paragraph(block, doc, image_dir)
                for image_name, image_path in images:
                    current_content.append(('hyperlink', (image_name, image_path)))
        elif isinstance(block, Table):
            table_text = ["=== 表格开始 ==="]
            prev_para = None
            for element in doc.element.body:
                if isinstance(element, CT_P):
                    prev_para = Paragraph(element, doc).text.strip()
                if element is block._element:
                    break
            if prev_para:
                table_text.append(f"表格标题: {prev_para}")
            for row in block.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                    cell_text = re.sub(r'\s+', ' ', cell_text).strip()
                    row_text.append(cell_text if cell_text else "[空]")
                table_text.append(" | ".join(row_text))
            table_text.append("=== 表格结束 ===")
            current_content.append(('table', table_text))
            images = extract_images_from_table(block, doc, image_dir)
            for image_name, image_path in images:
                current_content.append(('hyperlink', (image_name, image_path)))

    if current_section and current_content:
        print(
            f"分块 {current_section} 包含 {len([item for item in current_content if item[0] == 'hyperlink'])} 个超链接")
        sections[current_section] = current_content

    for section_title, content in sections.items():
        new_doc = Document()
        for item_type, item in content:
            if item_type == 'text':
                new_doc.add_paragraph(item.text, style=item.style)
            elif item_type == 'hyperlink':
                image_name, image_path = item
                # 使用相对路径
                rel_path = os.path.join("images", image_name)
                para = new_doc.add_paragraph()
                add_hyperlink(para, rel_path, f"图片: {image_name}")
                print(f"添加超链接到分块 {section_title}: {rel_path}")
            elif item_type == 'table':
                table_data = [line for line in item if not line.startswith('===') and not line.startswith('表格标题')]
                if table_data:
                    num_cols = len(table_data[0].split(' | '))
                    table = new_doc.add_table(rows=len(table_data), cols=num_cols)
                    for i, row_data in enumerate(table_data):
                        cells = table.rows[i].cells
                        for j, cell_text in enumerate(row_data.split(' | ')):
                            cells[j].text = cell_text
        sanitized_title = sanitize_filename(section_title)
        output_path = os.path.join(output_dir, f"{sanitized_title}.docx")
        try:
            new_doc.save(output_path)
            print(f"保存分块: {output_path}")
        except Exception as e:
            print(f"保存文件 {output_path} 失败: {e}")

    return sections


def main(temp_path_docx):
    """主函数：从文档提取目录并分块保存，图片替换为超链接"""
    sections = split_docx_by_catalog(temp_path_docx)
    return sections



# 示例调用
if __name__ == "__main__":
    temp_path_docx = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy2.docx"
    main(temp_path_docx)
