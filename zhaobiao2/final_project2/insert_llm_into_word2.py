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
# def image_to_base64(image_path):
#     """将图片转换为 base64 编码"""
#     with open(image_path, "rb") as image_file:
#         return base64.b64encode(image_file.read()).decode('utf-8')
#
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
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
# def read_docx(file_path, output_dir, target_sections=None):
#     """读取 Word 文件，提取文本和目标章节的特定数量图片，保留表格结构"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()
#     image_count = 0
#
#     # 图片计数器字典，用于每个章节分别计数
#     section_image_counters = {
#         "7、投标人概况": 0,
#         "3、法定代表人身份证明书": 0,
#         "4、法定代表人授权委托书": 0,
#         "11、项目负责人": 0
#     }
#
#     # 最大图片数量限制
#     max_images = {
#         "7、投标人概况": 10,
#         "3、法定代表人身份证明书": 6,
#         "4、法定代表人授权委托书": 6,
#         "11、项目负责人": 6
#     }
#
#     current_section = None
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
#             if in_directory and (para_text.startswith(
#                     ('1、', '2、', '3、', '4、', '5、', '6、', '7、', '8、', '9、', '10、', '11、')) or not para_text):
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
#             section_patterns = {
#                 "7、投标人概况": r'7[、\.\s]*投标人概况',
#                 "3、法定代表人身份证明书": r'3[、\.\s]*法定代表人身份证明书',
#                 "4、法定代表人授权委托书": r'4[、\.\s]*法定代表人授权委托书',
#                 "11、项目负责人": r'11[、\.\s]*项目负责人'
#             }
#
#             for section_name, pattern in section_patterns.items():
#                 if re.search(pattern, para_text) and not in_directory:
#                     current_section = section_name
#                     print(f"Entered target section: {section_name} - {para_text}")
#                     if para_text:
#                         text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                         if text_hash not in seen_hashes:
#                             seen_hashes.add(text_hash)
#                             full_text.append(para_text)
#                     break
#
#             # 检查是否退出当前章节（遇到下一个编号章节）
#             if current_section and re.search(r'^\d+[、\.\s]', para_text) and not any(
#                     re.search(pattern, para_text) for pattern in section_patterns.values()):
#                 next_section_num = re.match(r'^(\d+)', para_text)
#                 current_section_num = re.match(r'^(\d+)', current_section)
#                 if next_section_num and current_section_num:
#                     if int(next_section_num.group(1)) > int(current_section_num.group(1)):
#                         print(f"Exited section {current_section} at: {para_text}")
#                         current_section = None
#
#             # 复制段落文本
#             if para_text:
#                 text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#
#             # 处理段落图片 - 只处理目标章节且未达到图片数量限制
#             if current_section and section_image_counters[current_section] < max_images[current_section]:
#                 for run in para.runs:
#                     # 内联图片 (drawing)
#                     xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
#                     drawing_elements = xpath_drawing(run._element)
#                     for drawing in drawing_elements:
#                         blip_elements = etree.XPath('.//a:blip', namespaces=nsmap)(drawing)
#                         for blip in blip_elements:
#                             image_rid = blip.get(
#                                 '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid and image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#                                 image_path = os.path.join(output_dir,
#                                                           f'image_{current_section}_{section_image_counters[current_section]}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#                                 text = recognize_image(image_path)
#                                 print(
#                                     f"[{current_section}] Image {section_image_counters[current_section]} Recognition Result: {text}")
#                                 full_text.append(
#                                     f"[图片 {current_section} 第{section_image_counters[current_section] + 1}张 识别结果]:\n{text}")
#                                 section_image_counters[current_section] += 1
#                                 image_count += 1
#
#                     # 浮动图片 (shape)
#                     xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
#                     shape_elements = xpath_shape(run._element)
#                     for shape in shape_elements:
#                         blip_elements = etree.XPath('.//a:blip', namespaces=nsmap)(shape)
#                         for blip in blip_elements:
#                             image_rid = blip.get(
#                                 '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid and image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#                                 image_path = os.path.join(output_dir,
#                                                           f'image_{current_section}_float_{section_image_counters[current_section]}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#                                 text = recognize_image(image_path)
#                                 print(
#                                     f"[{current_section}] Floating Image {section_image_counters[current_section]} Recognition Result: {text}")
#                                 full_text.append(
#                                     f"[图片 {current_section} 第{section_image_counters[current_section] + 1}张 识别结果（浮动）]:\n{text}")
#                                 section_image_counters[current_section] += 1
#                                 image_count += 1
#
#         elif isinstance(block, Table):
#             table_text = ["=== 表格开始 ==="]
#             # 获取表格前面的段落作为标题
#             for element in doc.element.body:
#                 if hasattr(element, 'tag') and element.tag.endswith('p'):
#                     prev_para = Paragraph(element, doc).text.strip()
#                     break
#
#             if prev_para:
#                 table_text.append(f"表格标题: {prev_para}")
#
#             # 检查表格是否在目标章节中
#             should_process_images = False
#             if current_section and section_image_counters[current_section] < max_images[current_section]:
#                 should_process_images = True
#
#             for row in block.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     cell_text = re.sub(r'\s+', ' ', cell_text).strip()
#                     row_text.append(cell_text if cell_text else "[空]")
#
#                     # 处理表格中的图片
#                     if should_process_images:
#                         for para in cell.paragraphs:
#                             for run in para.runs:
#                                 # 内联图片
#                                 xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
#                                 drawing_elements = xpath_drawing(run._element)
#                                 for drawing in drawing_elements:
#                                     blip_elements = etree.XPath('.//a:blip', namespaces=nsmap)(drawing)
#                                     for blip in blip_elements:
#                                         image_rid = blip.get(
#                                             '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                                         if image_rid and image_rid in doc.part.related_parts and section_image_counters[
#                                             current_section] < max_images[current_section]:
#                                             image_part = doc.part.related_parts[image_rid]
#                                             image_data = image_part.blob
#                                             image_path = os.path.join(output_dir,
#                                                                       f'image_{current_section}_table_{section_image_counters[current_section]}.png')
#                                             with open(image_path, 'wb') as f:
#                                                 f.write(image_data)
#                                             text = recognize_image(image_path)
#                                             print(
#                                                 f"[{current_section}] Table Image {section_image_counters[current_section]} Recognition Result: {text}")
#                                             full_text.append(
#                                                 f"[图片 {current_section} 第{section_image_counters[current_section] + 1}张 识别结果（表格）]:\n{text}")
#                                             section_image_counters[current_section] += 1
#                                             image_count += 1
#
#                                             # 检查是否达到限制
#                                             if section_image_counters[current_section] >= max_images[current_section]:
#                                                 should_process_images = False
#                                                 break
#
#                                 # 浮动图片
#                                 xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
#                                 shape_elements = xpath_shape(run._element)
#                                 for shape in shape_elements:
#                                     blip_elements = etree.XPath('.//a:blip', namespaces=nsmap)(shape)
#                                     for blip in blip_elements:
#                                         image_rid = blip.get(
#                                             '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                                         if image_rid and image_rid in doc.part.related_parts and section_image_counters[
#                                             current_section] < max_images[current_section]:
#                                             image_part = doc.part.related_parts[image_rid]
#                                             image_data = image_part.blob
#                                             image_path = os.path.join(output_dir,
#                                                                       f'image_{current_section}_table_float_{section_image_counters[current_section]}.png')
#                                             with open(image_path, 'wb') as f:
#                                                 f.write(image_data)
#                                             text = recognize_image(image_path)
#                                             print(
#                                                 f"[{current_section}] Table Floating Image {section_image_counters[current_section]} Recognition Result: {text}")
#                                             full_text.append(
#                                                 f"[图片 {current_section} 第{section_image_counters[current_section] + 1}张 识别结果（表格浮动）]:\n{text}")
#                                             section_image_counters[current_section] += 1
#                                             image_count += 1
#
#                                             if section_image_counters[current_section] >= max_images[current_section]:
#                                                 should_process_images = False
#                                                 break
#                     if not should_process_images:
#                         break
#                 table_text.append(" | ".join(row_text))
#
#             table_text.append("=== 表格结束 ===")
#             if len(table_text) > 2:
#                 table_str = "\n".join(table_text)
#                 table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
#                 if table_hash not in seen_hashes:
#                     seen_hashes.add(table_hash)
#                     full_text.append(table_str)
#
#     # 打印各章节图片统计
#     print("\n=== 图片提取统计 ===")
#     for section, count in section_image_counters.items():
#         print(f"{section}: {count} 张图片")
#
#     print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
#     print("all_tables===========",
#           [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows][:10])
#     return "\n".join(full_text)
#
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
#
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
# output_dir = r'F:\Ubuntu\招标\output'
# output_txt_path = os.path.join(output_dir, '提取文本1.txt')
# output_docx_path = os.path.join(output_dir, '提取文本1.docx')
#
# # 调用修改后的函数（不再需要target_section参数）
# text = read_docx(input_dir, output_dir)
# print(text)
#
# # # 保存为 .txt 文件
# # save_text_to_file(text, output_txt_path)
#
# # 可选：保存为 .docx 文件
# save_text_to_word(text, output_docx_path)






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


def iter_block_items(parent):
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)

def image_to_base64(image_path):
    """将图片转换为 base64 编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

from config_loader import get_openai_client

# 从配置文件读取 OpenAI 客户端配置
client = get_openai_client()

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
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}},
                    ]
                }
            ],
            max_tokens=300
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Image recognition failed: {e}")
        return "图片识别失败"


def read_docx(file_path, output_dir, target_sections=None):
    """读取 Word 文件，提取指定章节的图片和文本"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    doc = Document(file_path)
    full_text = []
    seen_hashes = set()
    image_count = 0
    current_section = None
    section_image_counts = {section: 0 for section in target_sections} if target_sections else {}

    # 定义命名空间映射
    nsmap = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
        'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
    }

    # 目标章节图片数量限制
    section_limits = {
        "7、投标人概况": 10,
        "3、法定代表人身份证明书": float('inf'),  # 无限制
        "4、法定代表人授权委托书": float('inf'),
        "11、项目负责人": 6
    }

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para = block
            para_text = para.text.strip()

            # 检测进入目标章节
            for section_name in target_sections:
                if re.search(re.escape(section_name), para_text):
                    current_section = section_name
                    print(f"Entered section: {section_name}")
                    if para_text and section_name in section_limits:
                        text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
                        if text_hash not in seen_hashes:
                            seen_hashes.add(text_hash)
                            full_text.append(para_text)
                    break
            else:
                # 检查是否退出当前章节（遇到其他编号章节）
                if current_section and re.search(r'^\d+[、\.\s]', para_text) and para_text not in target_sections:
                    print(f"Exited section: {current_section}")
                    current_section = None

            # 添加普通文本（去重）
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8", errors="ignore")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)

            # 处理段落中的图片
            if current_section and section_image_counts.get(current_section, 0) < section_limits.get(current_section,
                                                                                                     0):
                for run in para.runs:
                    # 内联图片 (drawing)
                    xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
                    xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)

                    drawing_elements = xpath_drawing(run._element)
                    for drawing in drawing_elements:
                        blip_elements = xpath_blip(drawing)
                        for blip in blip_elements:
                            image_rid = blip.get(
                                '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                            if image_rid and image_rid in doc.part.related_parts:
                                image_part = doc.part.related_parts[image_rid]
                                image_data = image_part.blob
                                image_path = os.path.join(output_dir,
                                                          f'{current_section.replace("、", "_")}_image_{image_count}.png')

                                # 检查是否达到图片数量限制
                                if section_image_counts[current_section] >= section_limits[current_section]:
                                    continue

                                with open(image_path, 'wb') as f:
                                    f.write(image_data)

                                text = recognize_image(image_path)
                                section_image_counts[current_section] += 1
                                image_count += 1

                                print(f"[{current_section}] Image {image_count} Recognition Result: {text}")
                                full_text.append(
                                    f"\n[{current_section} - 图片 {section_image_counts[current_section]}]:\n{text}\n")

                    # 浮动图片 (shape)
                    xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
                    shape_elements = xpath_shape(run._element)
                    for shape in shape_elements:
                        blip_elements = xpath_blip(shape)
                        for blip in blip_elements:
                            image_rid = blip.get(
                                '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                            if image_rid and image_rid in doc.part.related_parts:
                                image_part = doc.part.related_parts[image_rid]
                                image_data = image_part.blob
                                image_path = os.path.join(output_dir,
                                                          f'{current_section.replace("、", "_")}_image_{image_count}_float.png')

                                if section_image_counts[current_section] >= section_limits[current_section]:
                                    continue

                                with open(image_path, 'wb') as f:
                                    f.write(image_data)

                                text = recognize_image(image_path)
                                section_image_counts[current_section] += 1
                                image_count += 1

                                print(f"[{current_section}] Floating Image {image_count} Recognition Result: {text}")
                                full_text.append(
                                    f"\n[{current_section} - 浮动图片 {section_image_counts[current_section]}]:\n{text}\n")

        elif isinstance(block, Table):
            # 处理表格中的图片
            if current_section and section_image_counts.get(current_section, 0) < section_limits.get(current_section,
                                                                                                     0):
                table_text = ["=== 表格开始 ==="]

                # 添加表格标题
                for element in doc.element.body:
                    if hasattr(element, 'tag') and element.tag.endswith('p'):
                        prev_para = Paragraph(element, doc).text.strip()
                        if prev_para:
                            table_text.append(f"表格标题: {prev_para}")
                        if element == block._element:
                            break

                # 处理表格单元格内容和图片
                for row in block.rows:
                    row_text = []
                    for cell in row.cells:
                        cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                        row_text.append(cell_text if cell_text else "[空]")

                        # 检查表格单元格中的图片
                        for para in cell.paragraphs:
                            for run in para.runs:
                                # 内联图片
                                xpath_drawing = etree.XPath('.//w:drawing', namespaces=nsmap)
                                xpath_blip = etree.XPath('.//a:blip', namespaces=nsmap)

                                drawing_elements = xpath_drawing(run._element)
                                for drawing in drawing_elements:
                                    blip_elements = xpath_blip(drawing)
                                    for blip in blip_elements:
                                        image_rid = blip.get(
                                            '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                                        if image_rid and image_rid in doc.part.related_parts and section_image_counts[
                                            current_section] < section_limits[current_section]:
                                            image_part = doc.part.related_parts[image_rid]
                                            image_data = image_part.blob
                                            image_path = os.path.join(output_dir,
                                                                      f'{current_section.replace("、", "_")}_table_image_{image_count}.png')

                                            with open(image_path, 'wb') as f:
                                                f.write(image_data)

                                            text = recognize_image(image_path)
                                            section_image_counts[current_section] += 1
                                            image_count += 1

                                            print(
                                                f"[{current_section}] Table Image {image_count} Recognition Result: {text}")
                                            full_text.append(
                                                f"\n[{current_section} - 表格图片 {section_image_counts[current_section]}]:\n{text}\n")

                                # 浮动图片
                                xpath_shape = etree.XPath('.//wps:shape', namespaces=nsmap)
                                shape_elements = xpath_shape(run._element)
                                for shape in shape_elements:
                                    blip_elements = xpath_blip(shape)
                                    for blip in blip_elements:
                                        image_rid = blip.get(
                                            '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                                        if image_rid and image_rid in doc.part.related_parts and section_image_counts[
                                            current_section] < section_limits[current_section]:
                                            image_part = doc.part.related_parts[image_rid]
                                            image_data = image_part.blob
                                            image_path = os.path.join(output_dir,
                                                                      f'{current_section.replace("、", "_")}_table_image_{image_count}_float.png')

                                            with open(image_path, 'wb') as f:
                                                f.write(image_data)

                                            text = recognize_image(image_path)
                                            section_image_counts[current_section] += 1
                                            image_count += 1

                                            print(
                                                f"[{current_section}] Table Floating Image {image_count} Recognition Result: {text}")
                                            full_text.append(
                                                f"\n[{current_section} - 表格浮动图片 {section_image_counts[current_section]}]:\n{text}\n")

                    table_text.append(" | ".join(row_text))
                table_text.append("=== 表格结束 ===")

                # 添加表格文本（如果有内容）
                if len(table_text) > 2:
                    table_str = "\n".join(table_text)
                    table_hash = hashlib.md5(table_str.encode("utf-8", errors="ignore")).hexdigest()
                    if table_hash not in seen_hashes:
                        seen_hashes.add(table_hash)
                        full_text.append(table_str)

    # 打印各章节图片统计
    print("\n=== 图片提取统计 ===")
    for section, count in section_image_counts.items():
        limit = section_limits.get(section, '无限制')
        print(f"{section}: {count}/{limit} 张图片")

    print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:20])
    return "\n".join(full_text)

def save_text_to_file(text, output_path):
    """将文本保存为 .txt 文件"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"✅ 已保存到：{output_path}")
    except PermissionError as e:
        print(f"Failed to save file: {e}")
        print("Please ensure the output directory is writable and the file is not open in another program.")
        raise
    except Exception as e:
        print(f"Error saving file: {e}")
        raise


# 使用示例
input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
output_dir = r'F:\Ubuntu\招标\output\full_file'

# 定义要提取的目标章节
target_sections = [
    "7、投标人概况",
    "3、法定代表人身份证明书",
    "4、法定代表人授权委托书",
    "11、项目负责人"
]

text = read_docx(input_dir, output_dir, target_sections)
print("\n" + "=" * 50)
print("提取结果：")
print(text)

# 保存结果
output_txt_path = os.path.join(output_dir, '指定章节图片提取.txt')
save_text_to_file(text, output_txt_path)
