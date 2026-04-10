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

# from openai import OpenAI
# from docx import Document
# from docx.shared import Pt
# from docx.text.paragraph import Paragraph
# import base64, os, gc
#
# # ========== 配置部分 ==========
# # client = OpenAI(
# #     api_key="YOUR_API_KEY",
# #     base_url="https://api.agicto.cn/v1"
# # )
#
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.wlai.vip/v1"
# )
#
#
# MODEL_NAME = "gpt-4o-mini"  # 支持图像输入的模型
#
# # doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# # # doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# # output_path = f"output_with_ocr_llm_run_all.docx"
#
#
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
#     # prompt = "请尽量完整地识别出图片中的所有文字。如果文字内容包含身份证、票据、证件号等，请保留完整数字。"
#     # prompt = "请尽量完整地识别出图片中的所有文字，包括证件号、数字等。"
#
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
#
#
# def main(doc,output_path):
#     # ========== 主循环 ==========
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
#     return output_path
#
# if __name__ == '__main__':
#     doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
#     output_path = f"output_with_ocr_llm_run_all111111.docx"
#     # ========== 打开 Word 文件 ==========
#     doc = Document(doc_path)
#     print("inline_shapes:", len(doc.inline_shapes))
#     output = main(doc, output_path)
#=================================================================================



from openai import OpenAI
from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph
import base64, os, gc

# 配置部分
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.wlai.vip/v1"
)
MODEL_NAME = "gpt-4o-mini"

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

def main(doc_path, output_path):
    # 检查文件是否存在
    if not os.path.exists(doc_path):
        raise FileNotFoundError(f"文件 {doc_path} 不存在")

    # 加载 Word 文档
    try:
        doc = Document(doc_path)
    except Exception as e:
        raise ValueError(f"无法加载 Word 文档 {doc_path}: {e}")

    # 主循环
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
    return doc  # 返回 Document 对象


if __name__ == '__main__':
    doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
    output_path = f"output_with_ocr_llm_run_all111111.docx"
    # ========== 打开 Word 文件 ==========
    doc = Document(doc_path)
    print("inline_shapes:", len(doc.inline_shapes))
    output = main(doc, output_path)
