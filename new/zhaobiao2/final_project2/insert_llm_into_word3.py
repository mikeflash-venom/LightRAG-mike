# import os
# from docx import Document
# from docx.shared import Inches
# from docx.oxml.ns import qn
# from docx.oxml.table import CT_Tbl
# from docx.oxml.text.paragraph import CT_P
# from docx.text.paragraph import Paragraph
# from docx.table import Table
# from PIL import Image
# import base64
# import re
# import hashlib
# from lxml import etree
# from openai import OpenAI
#
# # 初始化 OpenAI 客户端
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# def image_to_base64(image_path):
#     """将图片转换为 base64 编码"""
#     with open(image_path, "rb") as image_file:
#         return base64.b64encode(image_file.read()).decode('utf-8')
#
# def recognize_image(image_path):
#     """使用 OpenAI API 识别图片内容"""
#     try:
#         base64_image = image_to_base64(image_path)
#         response = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "user",
#                     "content": [
#                         {"type": "text", "text": "请识别图片中的文字或描述图片内容（使用中文）。"},
#                         {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}},
#                     ]
#                 }
#             ],
#             max_tokens=300
#         )
#         return response.choices[0].message.content
#     except Exception as e:
#         print(f"Image recognition failed: {e}")
#         return "图片识别失败"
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
# def read_docx(file_path, output_dir, target_section="3、法定代表人身份证明书"):
#     """读取 Word 文件，提取文本和目标章节的图片，保留表格结构"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#     image_count = 0
#     in_target_section = False
#     in_directory = False
#
#     # 定义命名空间映射
#     nsmap = {
#         'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
#         'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
#         'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
#     }
#
#     for block in iter_block_items(doc):
#         if isinstance(block, Paragraph):
#             para = block
#             para_text = para.text.strip()
#
#             # 检测目录
#             if para_text.startswith('目录') or para_text == '目 录':
#                 in_directory = True
#                 if para_text:
#                     text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                     if text_hash not in seen_hashes:
#                         seen_hashes.add(text_hash)
#                         full_text.append(para_text)
#                 continue
#             if in_directory and (para_text.startswith(('1、', '2、', '3、')) or not para_text):
#                 in_directory = False
#
#             if in_directory:
#                 if para_text:
#                     text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                     if text_hash not in seen_hashes:
#                         seen_hashes.add(text_hash)
#                         full_text.append(para_text)
#                 continue
#
#             # 检测目标章节
#             if re.search(r'3[、\.\s]*法定代表人身份证明书', para_text) and not in_directory:
#                 in_target_section = True
#                 print(f"Entered target section: {para_text}")
#                 if para_text:
#                     text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                     if text_hash not in seen_hashes:
#                         seen_hashes.add(text_hash)
#                         full_text.append(para_text)
#                 continue
#             if in_target_section and re.search(r'^\d+[、\.\s]', para_text) and not para_text.startswith('3、'):
#                 in_target_section = False
#                 print(f"Exited target section at: {para_text}")
#
#             # 复制段落文本
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#
#             # 处理段落图片
#             if in_target_section:
#                 for run in para.runs:
#                     xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
#                     xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
#                     xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)
#
#                     drawing_elements = xpath_drawing(run._element)
#                     for drawing in drawing_elements:
#                         blip_elements = xpath_blip(drawing)
#                         for blip in blip_elements:
#                             image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#                                 image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#                                 text = recognize_image(image_path)
#                                 print(f"Image {image_count} (from paragraph) Recognition Result: {text}")
#                                 full_text.append(f"[图片 {image_count} 识别结果]:\n{text}")
#                                 image_count += 1
#
#                     shape_elements = xpath_shape(run._element)
#                     for shape in shape_elements:
#                         blip_elements = xpath_blip(shape)
#                         for blip in blip_elements:
#                             image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#                                 image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#                                 text = recognize_image(image_path)
#                                 print(f"Image {image_count} (from shape) Recognition Result: {text}")
#                                 full_text.append(f"[图片 {image_count} 识别结果（浮动）]:\n{text}")
#                                 image_count += 1
#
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
#             if in_target_section:
#                 print(f"Found table in target section, title: {prev_para}")
#             for row in block.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     cell_text = re.sub(r'\s+', ' ', cell_text).strip()
#                     row_text.append(cell_text if cell_text else "[空]")
#                     if in_target_section:
#                         print(f"Table cell content: {cell_text}")
#                         for para in cell.paragraphs:
#                             for run in para.runs:
#                                 xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
#                                 xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
#                                 xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)
#                                 drawing_elements = xpath_drawing(run._element)
#                                 for drawing in drawing_elements:
#                                     blip_elements = xpath_blip(drawing)
#                                     for blip in blip_elements:
#                                         image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                                         if image_rid in doc.part.related_parts:
#                                             image_part = doc.part.related_parts[image_rid]
#                                             image_data = image_part.blob
#                                             image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                             with open(image_path, 'wb') as f:
#                                                 f.write(image_data)
#                                             text = recognize_image(image_path)
#                                             print(f"Image {image_count} (from table) Recognition Result: {text}")
#                                             full_text.append(f"[图片 {image_count} 识别结果（表格）]:\n{text}")
#                                             image_count += 1
#                                 shape_elements = xpath_shape(run._element)
#                                 for shape in shape_elements:
#                                     blip_elements = xpath_blip(shape)
#                                     for blip in blip_elements:
#                                         image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                                         if image_rid in doc.part.related_parts:
#                                             image_part = doc.part.related_parts[image_rid]
#                                             image_data = image_part.blob
#                                             image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                             with open(image_path, 'wb') as f:
#                                                 f.write(image_data)
#                                             text = recognize_image(image_path)
#                                             print(f"Image {image_count} (from table shape) Recognition Result: {text}")
#                                             full_text.append(f"[图片 {image_count} 识别结果（表格浮动）]:\n{text}")
#                                             image_count += 1
#                 if any(cell_text != "[空]" for cell_text in row_text):
#                     table_text.append(" | ".join(row_text))
#                 table_text.append(" | ".join(row_text))
#             table_text.append("=== 表格结束 ===")
#             if len(table_text) > 2:
#                 table_str = "\n".join(table_text)
#                 table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
#                 if table_hash not in seen_hashes:
#                     seen_hashes.add(table_hash)
#                     full_text.append(table_str)
#
#     print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
#     print("all_tables===========", [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows][:10])
#     return "\n".join(full_text)
#
# def save_text_to_file(text, output_path):
#     """将文本保存为 .txt 文件"""
#     try:
#         with open(output_path, 'w', encoding='utf-8') as f:
#             f.write(text)
#         print(f"✅ 已保存到：{output_path}")
#     except PermissionError as e:
#         print(f"Failed to save file: {e}")
#         print("Please ensure the output directory is writable and the file is not open in another program.")
#         raise
#     except Exception as e:
#         print(f"Error saving file: {e}")
#         raise
#
# def save_text_to_word(text, output_path):
#     """将文本保存为 .docx 文件，保留换行"""
#     try:
#         doc = Document()
#         for line in text.split("\n"):
#             doc.add_paragraph(line)
#         doc.save(output_path)
#         print(f"✅ 已保存到：{output_path}")
#     except PermissionError as e:
#         print(f"Failed to save document: {e}")
#         print("Please ensure the output directory is writable and the file is not open in another program.")
#         raise
#     except Exception as e:
#         print(f"Error saving document: {e}")
#         raise
#
# # 使用示例
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
# output_dir = r'F:\Ubuntu\招标\output'
# output_txt_path = os.path.join(output_dir, '提取文本.txt')
# output_docx_path = os.path.join(output_dir, '提取文本.docx')
#
# text = read_docx(input_dir, output_dir)
# print(text)
#
# # 保存为 .txt 文件
# save_text_to_file(text, output_txt_path)
#
# # 可选：保存为 .docx 文件
# save_text_to_word(text, output_docx_path)
#
#
#
# # “3、法定代表人身份证明书” 这一章改成 “7、投标人概况” 这一章的前10张图和“3、法定代表人身份证明书”和“4、法定代表人授权委托书”和“11、项目负责人”前六张图片 只需要识别“7、投标人概况” 这一章的前10张图和“3、法定代表人身份证明书”和“4、法定代表人授权委托书”和“11、项目负责人”前六张图片


import os
from docx import Document
from docx.shared import Inches
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.text.paragraph import Paragraph
from docx.table import Table
from PIL import Image
import base64
import re
import hashlib
from lxml import etree
from openai import OpenAI

# 初始化 OpenAI 客户端
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)


def image_to_base64(image_path):
    """将图片转换为 base64 编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def recognize_image(image_path):
    """使用 OpenAI API 识别图片内容"""
    try:
        base64_image = image_to_base64(image_path)
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "请识别图片中的文字或描述图片内容（使用中文）。"},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                    ]
                }
            ],
            max_tokens=300
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Image recognition failed: {e}")
        return "图片识别失败"


def iter_block_items(parent):
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def read_docx(file_path, output_dir):
    """读取 Word 文件，提取文本和目标章节的图片，保留表格结构"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    doc = Document(file_path)
    full_text = []
    seen_hashes = set()
    image_count = 0

    # 章节控制
    current_section = None
    section_image_count = 0

    # 定义章节图片限制
    section_limits = {
        "7、投标人概况": 10,
        "11、项目负责人": 6,
        "3、法定代表人身份证明书": float('inf'),
        "4、法定代表人授权委托书": float('inf')
    }

    nsmap = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
        'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
    }

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para = block
            para_text = para.text.strip()

            # 检测目标章节
            found_section = None
            for sec in section_limits.keys():
                if re.search(rf'{sec}', para_text):
                    found_section = sec
                    break

            if found_section:
                current_section = found_section
                section_image_count = 0
                print(f"进入章节: {current_section}")

            # 段落文本去重保存
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)

            # 处理段落图片
            if current_section in section_limits and section_image_count < section_limits[current_section]:
                for run in para.runs:
                    xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
                    xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
                    xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)

                    # 普通图片
                    drawing_elements = xpath_drawing(run._element)
                    for drawing in drawing_elements:
                        blip_elements = xpath_blip(drawing)
                        for blip in blip_elements:
                            image_rid = blip.get(
                                '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                            if image_rid in doc.part.related_parts:
                                if section_image_count >= section_limits[current_section]:
                                    continue
                                image_part = doc.part.related_parts[image_rid]
                                image_data = image_part.blob
                                image_path = os.path.join(output_dir, f'image_{image_count}.png')
                                with open(image_path, 'wb') as f:
                                    f.write(image_data)
                                text = recognize_image(image_path)
                                full_text.append(f"[图片 {image_count} 识别结果]:\n{text}")
                                image_count += 1
                                section_image_count += 1

                    # 浮动图片
                    shape_elements = xpath_shape(run._element)
                    for shape in shape_elements:
                        blip_elements = xpath_blip(shape)
                        for blip in blip_elements:
                            image_rid = blip.get(
                                '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                            if image_rid in doc.part.related_parts:
                                if section_image_count >= section_limits[current_section]:
                                    continue
                                image_part = doc.part.related_parts[image_rid]
                                image_data = image_part.blob
                                image_path = os.path.join(output_dir, f'image_{image_count}.png')
                                with open(image_path, 'wb') as f:
                                    f.write(image_data)
                                text = recognize_image(image_path)
                                full_text.append(f"[图片 {image_count} 识别结果（浮动）]:\n{text}")
                                image_count += 1
                                section_image_count += 1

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
                    row_text.append(cell_text if cell_text else "[空]")
                    # 表格内图片
                    if current_section in section_limits and section_image_count < section_limits[current_section]:
                        for para in cell.paragraphs:
                            for run in para.runs:
                                xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
                                xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
                                xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)

                                drawing_elements = xpath_drawing(run._element)
                                for drawing in drawing_elements:
                                    blip_elements = xpath_blip(drawing)
                                    for blip in blip_elements:
                                        image_rid = blip.get(
                                            '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                                        if image_rid in doc.part.related_parts:
                                            if section_image_count >= section_limits[current_section]:
                                                continue
                                            image_part = doc.part.related_parts[image_rid]
                                            image_data = image_part.blob
                                            image_path = os.path.join(output_dir, f'image_{image_count}.png')
                                            with open(image_path, 'wb') as f:
                                                f.write(image_data)
                                            text = recognize_image(image_path)
                                            full_text.append(f"[图片 {image_count} 识别结果（表格）]:\n{text}")
                                            image_count += 1
                                            section_image_count += 1

                                shape_elements = xpath_shape(run._element)
                                for shape in shape_elements:
                                    blip_elements = xpath_blip(shape)
                                    for blip in blip_elements:
                                        image_rid = blip.get(
                                            '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                                        if image_rid in doc.part.related_parts:
                                            if section_image_count >= section_limits[current_section]:
                                                continue
                                            image_part = doc.part.related_parts[image_rid]
                                            image_data = image_part.blob
                                            image_path = os.path.join(output_dir, f'image_{image_count}.png')
                                            with open(image_path, 'wb') as f:
                                                f.write(image_data)
                                            text = recognize_image(image_path)
                                            full_text.append(f"[图片 {image_count} 识别结果（表格浮动）]:\n{text}")
                                            image_count += 1
                                            section_image_count += 1
                table_text.append(" | ".join(row_text))
            table_text.append("=== 表格结束 ===")
            table_str = "\n".join(table_text)
            table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
            if table_hash not in seen_hashes:
                seen_hashes.add(table_hash)
                full_text.append(table_str)

    return "\n".join(full_text)


def save_text_to_file(text, output_path):
    """将文本保存为 .txt 文件"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"✅ 已保存到：{output_path}")
    except Exception as e:
        print(f"保存失败: {e}")
        raise


def save_text_to_word(text, output_path):
    """将文本保存为 .docx 文件"""
    try:
        doc = Document()
        for line in text.split("\n"):
            doc.add_paragraph(line)
        doc.save(output_path)
        print(f"✅ 已保存到：{output_path}")
    except Exception as e:
        print(f"保存失败: {e}")
        raise


# ================= 使用示例 =================
# input_file = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
input_file = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy_org.docx'
output_dir = r'F:\Ubuntu\招标\output\full_file1'
output_txt_path = os.path.join(output_dir, '提取文本.txt')
output_docx_path = os.path.join(output_dir, '提取文本.docx')

text = read_docx(input_file, output_dir)

# save_text_to_file(text, output_txt_path)
save_text_to_word(text, output_docx_path)







