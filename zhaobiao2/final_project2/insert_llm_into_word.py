# import fitz  # PyMuPDF
# from openai import OpenAI
# from docx import Document
# from docx.shared import Pt
# import base64, io, os
#
# # from zhaobiao2.final_project2_copy.insert_llm_into_docx import doc_path
#
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.wlai.vip/v1"
# )
#
# MODEL_NAME = "gpt-4o-mini"
#
# def ocr_with_llm(image_bytes):
#     img_base64 = base64.b64encode(image_bytes).decode("utf-8")
#     prompt = "请尽量完整地识别出图片中的所有文字，包括证件号、数字等。"
#
#     resp = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {
#                 "role": "user",
#                 "content": [
#                     {"type": "text", "text": prompt},
#                     {"type": "image_url", "image_url": f"data:image/png;base64,{img_base64}"}
#                 ],
#             }
#         ]
#     )
#
#     msg = resp.choices[0].message
#     if isinstance(msg, dict):
#         content = msg.get("content", "")
#     else:
#         content = getattr(msg, "content", "")
#     return (content or "(未识别到文字)").strip()
#
# def process_pdf(pdf_path, output_docx):
#     doc = Document()
#     pdf = fitz.open(pdf_path)
#
#     for page_index, page in enumerate(pdf):
#         doc.add_heading(f"第 {page_index + 1} 页", level=1)
#
#         # 1️⃣ 提取页面文字
#         text = page.get_text("text")
#         if text.strip():
#             doc.add_paragraph(text)
#         else:
#             doc.add_paragraph("(此页无文字内容)")
#
#         # 2️⃣ 提取图片并 OCR
#         images = page.get_images(full=True)
#         for img_index, img in enumerate(images):
#             xref = img[0]
#             base_image = pdf.extract_image(xref)
#             image_bytes = base_image["image"]
#
#             # 保存图片
#             img_name = f"page{page_index+1}_img{img_index+1}.png"
#             with open(img_name, "wb") as f:
#                 f.write(image_bytes)
#
#             # 插入图片到 Word
#             doc.add_picture(img_name, width=Pt(300))
#
#             # OCR 识别
#             print(f"🧠 正在识别第 {page_index+1} 页的图片 {img_index+1} ...")
#             ocr_text = ocr_with_llm(image_bytes)
#             doc.add_paragraph(f"—— OCR识别结果 ——\n{ocr_text}\n—— 识别结束 ——").style = 'Intense Quote'
#
#             os.remove(img_name)
#
#     pdf.close()
#     doc.save(output_docx)
#     print(f"✅ 已完成：{output_docx}")
#
# # 示例调用
# # process_pdf("F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\投标文件-投标文件盖章版.pdf", "output_pdf.docx")
#
# process_pdf("E:\\专利\\资料\\投标文件-投标文件盖章版1-副本_加水印_加水印.pdf", "output_pdf_test.docx")

#===================================================================================

from openai import OpenAI
from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph
import base64, os, gc

# ========== 配置部分 ==========
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.wlai.vip/v1"
)


MODEL_NAME = "gpt-4o-mini"  # 支持图像输入的模型

# doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# # doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# output_path = f"output_with_ocr_llm_run_all.docx"



def find_paragraph_for_shape(shape, doc_part):
    """在 XML 层找到图片所在的 Paragraph"""
    el = shape._inline
    while el is not None:
        parent = getattr(el, 'getparent', lambda: None)()
        if parent is None:
            break
        if parent.tag.endswith('p'):
            return Paragraph(parent, doc_part)
        el = parent
    return None

def ocr_with_llm(image_path):
    """用大模型识别图片中的文字"""
    with open(image_path, "rb") as f:
        img_base64 = base64.b64encode(f.read()).decode("utf-8")

    prompt = "请识别这张图片中包含的所有文字内容，按自然阅读顺序输出，不要解释。"
    # prompt = "请尽量完整地识别出图片中的所有文字。如果文字内容包含身份证、票据、证件号等，请保留完整数字。"
    # prompt = "请尽量完整地识别出图片中的所有文字，包括证件号、数字等。"

    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": f"data:image/png;base64,{img_base64}"}
                ]
            }
        ]
    )
    text = resp.choices[0].message.content.strip()
    return text or "(未识别到文字)"



def main(doc,output_path):
    # ========== 主循环 ==========
    for i, shape in enumerate(doc.inline_shapes):
        try:
            # 提取图片
            rId = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
            img_part = doc.part.related_parts[rId]
            img_bytes = img_part.blob

            temp_filename = f"temp_image_{i}.png"
            with open(temp_filename, "wb") as f:
                f.write(img_bytes)

            # 识别图片
            print(f"🧠 正在识别图片 {i} ...")
            ocr_text = ocr_with_llm(temp_filename)

            # 找到图片所在段落并插入文字
            paragraph = find_paragraph_for_shape(shape, doc.part)
            if paragraph is not None:
                run = paragraph.add_run(f"\n—— OCR识别结果 ——\n{ocr_text}\n—— 识别结束 ——\n")
                run.font.size = Pt(9)
                print(f"✅ 图片 {i} 识别完成并插入。")
            else:
                print(f"⚠️ 图片 {i} 未找到 paragraph，跳过。")

            os.remove(temp_filename)

        except Exception as e:
            print(f"⚠️ shape {i} 处理失败: {e}")

    gc.collect()
    doc.save(output_path)
    print(f"✅ 处理完成，结果保存为：{output_path}")
    return output_path

if __name__ == '__main__':
    doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
    output_path = f"output_with_ocr_llm_run_all111111.docx"
    # ========== 打开 Word 文件 ==========
    doc = Document(doc_path)
    print("inline_shapes:", len(doc.inline_shapes))
    output = main(doc, output_path)
#=================================================================================



# from openai import OpenAI
# from docx import Document
# from docx.shared import Pt
# from docx.text.paragraph import Paragraph
# import base64, os, gc
#
# # 配置部分
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.wlai.vip/v1"
# )
# MODEL_NAME = "gpt-4o-mini"
#
# def find_paragraph_for_shape(shape, doc_part):
#     """在 XML 层找到图片所在的 Paragraph"""
#     el = shape._inline
#     while el is not None:
#         parent = getattr(el, 'getparent', lambda: None)()
#         if parent is None:
#             break
#         if parent.tag.endswith('p'):
#             return Paragraph(parent, doc_part)
#         el = parent
#     return None
#
# def ocr_with_llm(image_path):
#     """用大模型识别图片中的文字"""
#     with open(image_path, "rb") as f:
#         img_base64 = base64.b64encode(f.read()).decode("utf-8")
#
#     prompt = "请识别这张图片中包含的所有文字内容，按自然阅读顺序输出，不要解释。"
#     resp = client.chat.completions.create(
#         model=MODEL_NAME,
#         messages=[
#             {
#                 "role": "user",
#                 "content": [
#                     {"type": "text", "text": prompt},
#                     {"type": "image_url", "image_url": f"data:image/png;base64,{img_base64}"}
#                 ]
#             }
#         ]
#     )
#     text = resp.choices[0].message.content.strip()
#     return text or "(未识别到文字)"
#
# def main(doc_path, output_path):
#     # 检查文件是否存在
#     if not os.path.exists(doc_path):
#         raise FileNotFoundError(f"文件 {doc_path} 不存在")
#
#     # 加载 Word 文档
#     try:
#         doc = Document(doc_path)
#     except Exception as e:
#         raise ValueError(f"无法加载 Word 文档 {doc_path}: {e}")
#
#     # 主循环
#     for i, shape in enumerate(doc.inline_shapes):
#         try:
#             # 提取图片
#             rId = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
#             img_part = doc.part.related_parts[rId]
#             img_bytes = img_part.blob
#
#             temp_filename = f"temp_image_{i}.png"
#             with open(temp_filename, "wb") as f:
#                 f.write(img_bytes)
#
#             # 识别图片
#             print(f"🧠 正在识别图片 {i} ...")
#             ocr_text = ocr_with_llm(temp_filename)
#
#             # 找到图片所在段落并插入文字
#             paragraph = find_paragraph_for_shape(shape, doc.part)
#             if paragraph is not None:
#                 run = paragraph.add_run(f"\n—— OCR识别结果 ——\n{ocr_text}\n—— 识别结束 ——\n")
#                 run.font.size = Pt(9)
#                 print(f"✅ 图片 {i} 识别完成并插入。")
#             else:
#                 print(f"⚠️ 图片 {i} 未找到 paragraph，跳过。")
#
#             os.remove(temp_filename)
#
#         except Exception as e:
#             print(f"⚠️ shape {i} 处理失败: {e}")
#
#     gc.collect()
#     doc.save(output_path)
#     print(f"✅ 处理完成，结果保存为：{output_path}")
#     return doc  # 返回 Document 对象
#
#
# if __name__ == '__main__':
#     doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
#     output_path = f"output_with_ocr_llm_run_all111111.docx"
#     # ========== 打开 Word 文件 ==========
#     doc = Document(doc_path)
#     print("inline_shapes:", len(doc.inline_shapes))
#     output = main(doc, output_path)


# import os
# from docx import Document
# from docx.shared import Inches
# from PIL import Image
# import base64
# import io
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
# def extract_and_recognize_images(doc_path, output_dir):
#     """处理单个 Word 文件：提取图片、识别并保存结果"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(doc_path)
#     new_doc = Document()
#     image_count = 0
#
#     for para in doc.paragraphs:
#         new_doc.add_paragraph(para.text)  # 复制文本内容
#         for run in para.runs:
#             # 使用 XPath 查找图片元素
#             drawing_elements = run._element.xpath('.//w:drawing')
#             for drawing in drawing_elements:
#                 blip_elements = drawing.xpath('.//a:blip')
#                 if blip_elements:
#                     for blip in blip_elements:
#                         image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                         if image_rid in doc.part.related_parts:
#                             image_part = doc.part.related_parts[image_rid]
#                             image_data = image_part.blob
#
#                             # 保存图片到临时文件
#                             image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                             with open(image_path, 'wb') as f:
#                                 f.write(image_data)
#
#                             # 使用 OpenAI API 识别图片
#                             text = recognize_image(image_path)
#                             print(f"Image {image_count} Recognition Result: {text}")
#
#                             # 将识别结果添加到新文档
#                             new_doc.add_paragraph(f"[图片 {image_count} 识别结果]:\n{text}")
#                             image_count += 1
#
#     # 保存新文档
#     output_doc_path = os.path.join(output_dir, f"processed_{os.path.basename(doc_path)}")
#     new_doc.save(output_doc_path)
#     print(f"Processed document saved as: {output_doc_path}")
#
# def batch_process_word_files(input_dir, output_dir):
#     """批量处理 Word 文件"""
#     if not os.path.isdir(input_dir):
#         raise NotADirectoryError(f"输入路径 {input_dir} 不是一个目录")
#     for filename in os.listdir(input_dir):
#         if filename.endswith('.docx'):
#             doc_path = os.path.join(input_dir, filename)
#             print(f"Processing: {doc_path}")
#             extract_and_recognize_images(doc_path, output_dir)
#
#
# # 配置输入和输出目录
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'  # 替换为 Word 文件所在目录
# output_dir = r'.\output\folder'  # 替换为输出目录
# 单个word文件
# extract_and_recognize_images(input_dir, output_dir)
# 执行批量处理
# batch_process_word_files(input_dir, output_dir)



#=====================================================================

# import os
# from docx import Document
# from docx.shared import Inches
# from PIL import Image
# import base64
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
# def extract_and_recognize_images(doc_path, output_dir, target_section="3、法定代表人身份证明书"):
#     """处理单个 Word 文件：提取指定章节中的图片、识别并保存结果"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(doc_path)
#     new_doc = Document()
#     image_count = 0
#     in_target_section = False
#
#     for para in doc.paragraphs:
#         # 检查是否进入目标章节
#         if target_section in para.text:
#             in_target_section = True
#             new_doc.add_paragraph(para.text)
#             continue
#         # 检查是否离开目标章节（假设下一个同级标题结束章节）
#         if in_target_section and para.style.name.startswith('Heading'):
#             in_target_section = False
#
#         # 复制段落文本
#         new_doc.add_paragraph(para.text)
#
#         # 如果在目标章节中，处理图片
#         if in_target_section:
#             for run in para.runs:
#                 drawing_elements = run._element.xpath('.//w:drawing')
#                 for drawing in drawing_elements:
#                     blip_elements = drawing.xpath('.//a:blip')
#                     if blip_elements:
#                         for blip in blip_elements:
#                             image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#
#                                 # 保存图片到临时文件
#                                 image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#
#                                 # 使用 OpenAI API 识别图片
#                                 text = recognize_image(image_path)
#                                 print(f"Image {image_count} Recognition Result: {text}")
#
#                                 # 将识别结果添加到新文档
#                                 new_doc.add_paragraph(f"[图片 {image_count} 识别结果]:\n{text}")
#                                 image_count += 1
#
#     # 保存新文档
#     output_doc_path = os.path.join(output_dir, f"processed_{os.path.basename(doc_path)}")
#     new_doc.save(output_doc_path)
#     print(f"Processed document saved as: {output_doc_path}")
#
# def batch_process_word_files(input_dir, output_dir):
#     """批量处理 Word 文件"""
#     if not os.path.isdir(input_dir):
#         raise NotADirectoryError(f"输入路径 {input_dir} 不是一个目录")
#     for filename in os.listdir(input_dir):
#         if filename.endswith('.docx'):
#             doc_path = os.path.join(input_dir, filename)
#             print(f"Processing: {doc_path}")
#             extract_and_recognize_images(doc_path, output_dir)
#
# # 配置输入和输出目录
# # input_dir = r'F:\Ubuntu\招标\zhao'  # 替换为包含 Word 文件的目录
# # output_dir = r'F:\Ubuntu\招标\output'  # 输出目录
#
# # 执行批量处理
# # batch_process_word_files(input_dir, output_dir)
#
#
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'  # 替换为 Word 文件所在目录
# output_dir = r'.\output\folder1'  # 替换为输出目录
# # 单个word文件
# extract_and_recognize_images(input_dir, output_dir)


#===============================================
# # 包含表格
# import os
# from docx import Document
# from docx.shared import Inches
# from PIL import Image
# import base64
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
#
#
# def extract_and_recognize_images(doc_path, output_dir, target_section="3、法定代表人身份证明书"):
#     """处理单个 Word 文件：提取指定章节中的图片、表格文字、段落文字"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(doc_path)
#     new_doc = Document()
#     image_count = 0
#     in_target_section = False
#
#     def process_paragraph(para, new_doc):
#         nonlocal image_count  # ✅ 必须放在函数开头
#
#         new_doc.add_paragraph(para.text)
#         # 提取图片
#         for run in para.runs:
#             drawing_elements = run._element.xpath('.//w:drawing')
#             for drawing in drawing_elements:
#                 blip_elements = drawing.xpath('.//a:blip')
#                 for blip in blip_elements:
#                     image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                     if image_rid in doc.part.related_parts:
#                         image_part = doc.part.related_parts[image_rid]
#                         image_data = image_part.blob
#
#                         image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                         with open(image_path, 'wb') as f:
#                             f.write(image_data)
#
#                         text = recognize_image(image_path)
#                         print(f"Image {image_count} Recognition Result: {text}")
#                         new_doc.add_paragraph(f"[图片 {image_count} 识别结果]:\n{text}")
#                         image_count += 1  # ✅ 可以安全使用
#
#     for para in doc.paragraphs:
#         if target_section in para.text:
#             in_target_section = True
#             new_doc.add_paragraph(para.text)
#             continue
#
#         if in_target_section and para.style.name.startswith('Heading'):
#             in_target_section = False
#
#         if in_target_section:
#             process_paragraph(para, new_doc)
#         else:
#             new_doc.add_paragraph(para.text)
#
#     # ✅ 处理表格
#     for table in doc.tables:
#         for row in table.rows:
#             for cell in row.cells:
#                 for para in cell.paragraphs:
#                     process_paragraph(para, new_doc)
#
#     output_doc_path = os.path.join(output_dir, f"processed_{os.path.basename(doc_path)}")
#     new_doc.save(output_doc_path)
#     print(f"Processed document saved as: {output_doc_path}")
#
#
# def extract_and_recognize_images1111(doc_path, output_dir, target_section="3、法定代表人身份证明书"):
#     """处理单个 Word 文件：提取指定章节中的图片（包括表格中的图片）、识别并保存结果"""
#     if not os.path.exists(output_dir):
#         os.makedirs(output_dir)
#
#     doc = Document(doc_path)
#     new_doc = Document()
#     image_count = 0
#     in_target_section = False
#
#     # 遍历段落
#     for para in doc.paragraphs:
#         # 检查是否进入目标章节
#         if target_section in para.text:
#             in_target_section = True
#             new_doc.add_paragraph(para.text)
#             continue
#         # 检查是否离开目标章节（假设下一个同级标题结束章节）
#         if in_target_section and para.style.name.startswith('Heading'):
#             in_target_section = False
#
#         # 复制段落文本
#         new_doc.add_paragraph(para.text)
#
#         # 如果在目标章节中，处理段落中的图片
#         if in_target_section:
#             for run in para.runs:
#                 drawing_elements = run._element.xpath('.//w:drawing')
#                 for drawing in drawing_elements:
#                     blip_elements = drawing.xpath('.//a:blip')
#                     if blip_elements:
#                         for blip in blip_elements:
#                             image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                             if image_rid in doc.part.related_parts:
#                                 image_part = doc.part.related_parts[image_rid]
#                                 image_data = image_part.blob
#
#                                 # 保存图片到临时文件
#                                 image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                 with open(image_path, 'wb') as f:
#                                     f.write(image_data)
#
#                                 # 使用 OpenAI API 识别图片
#                                 text = recognize_image(image_path)
#                                 print(f"Image {image_count} (from paragraph) Recognition Result: {text}")
#
#                                 # 将识别结果添加到新文档
#                                 new_doc.add_paragraph(f"[图片 {image_count} 识别结果]:\n{text}")
#                                 image_count += 1
#
#     # 遍历表格
#     for table in doc.tables:
#         for row in table.rows:
#             for cell in row.cells:
#                 for para in cell.paragraphs:
#                     # 如果在目标章节中，处理表格单元格中的图片
#                     if in_target_section:
#                         for run in para.runs:
#                             drawing_elements = run._element.xpath('.//w:drawing')
#                             for drawing in drawing_elements:
#                                 blip_elements = drawing.xpath('.//a:blip')
#                                 if blip_elements:
#                                     for blip in blip_elements:
#                                         image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#                                         if image_rid in doc.part.related_parts:
#                                             image_part = doc.part.related_parts[image_rid]
#                                             image_data = image_part.blob
#
#                                             # 保存图片到临时文件
#                                             image_path = os.path.join(output_dir, f'image_{image_count}.png')
#                                             with open(image_path, 'wb') as f:
#                                                 f.write(image_data)
#
#                                             # 使用 OpenAI API 识别图片
#                                             text = recognize_image(image_path)
#                                             print(f"Image {image_count} (from table) Recognition Result: {text}")
#
#                                             # 将识别结果添加到新文档
#                                             new_doc.add_paragraph(f"[图片 {image_count} 识别结果（表格）]:\n{text}")
#                                             image_count += 1
#
#     # 保存新文档
#     output_doc_path = os.path.join(output_dir, f"processed_{os.path.basename(doc_path)}")
#     new_doc.save(output_doc_path)
#     print(f"Processed document saved as: {output_doc_path}")
#
# def batch_process_word_files(input_dir, output_dir):
#     """批量处理 Word 文件"""
#     if not os.path.isdir(input_dir):
#         raise NotADirectoryError(f"输入路径 {input_dir} 不是一个目录")
#     for filename in os.listdir(input_dir):
#         if filename.endswith('.docx'):
#             doc_path = os.path.join(input_dir, filename)
#             print(f"Processing: {doc_path}")
#             extract_and_recognize_images(doc_path, output_dir)
#
# # 配置输入和输出目录
# # input_dir = r'F:\Ubuntu\招标\zhao'  # 替换为包含 Word 文件的目录
# # output_dir = r'.\output\folder1'  # 输出目录
# #
# # # 执行批量处理
# # batch_process_word_files(input_dir, output_dir)
#
# # # 单文件处理（注释掉，因为你当前使用批量处理）
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
# output_dir = r'.\output\folder2'
# extract_and_recognize_images(input_dir, output_dir)



