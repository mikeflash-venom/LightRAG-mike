



# from docx import Document
# from docx.shared import Pt
# from docx.text.paragraph import Paragraph
# from paddleocr import PaddleOCR
# import os, gc
#
# # ========== 路径设置 ==========
# doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy2.docx"
# output_path = r"output_with_ocr_final.docx"
#
# # ========== 初始化 OCR ==========
# ocr = PaddleOCR(lang='ch', use_textline_orientation=True)
#
# # ========== 打开 Word 文档 ==========
# doc = Document(doc_path)
# print("inline_shapes:", len(doc.inline_shapes))
#
# # ========== 工具函数：找到图片所在段落 ==========
# def find_paragraph_for_shape(shape, doc_part):
#     el = shape._inline
#     while el is not None:
#         parent = getattr(el, 'getparent', lambda: None)()
#         if parent is None:
#             break
#         # 找到 <w:p> 段落节点
#         if parent.tag.endswith('p'):
#             return Paragraph(parent, doc_part)
#         el = parent
#     return None
#
# # ========== 主循环 ==========
# for i, shape in enumerate(doc.inline_shapes):
#     try:
#         # 提取图片数据
#         rId = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
#         img_part = doc.part.related_parts[rId]
#         img_bytes = img_part.blob
#
#         temp_filename = f"temp_image_{i}.png"
#         with open(temp_filename, "wb") as f:
#             f.write(img_bytes)
#
#         # OCR识别
#         result = ocr.predict(temp_filename)
#         text_lines = [line[1][0] for line in result[0]] if result and len(result) > 0 else []
#         ocr_text = "\n".join(text_lines) if text_lines else "(未识别到文字)"
#
#         # 找到图片所在段落
#         paragraph = find_paragraph_for_shape(shape, doc.part)
#         if paragraph is not None:
#             run = paragraph.add_run(f"\n—— OCR识别结果 ——\n{ocr_text}\n—— 识别结束 ——\n")
#             run.font.size = Pt(9)
#             print(f"✅ 图片 {i} 识别完成并插入。")
#         else:
#             print(f"⚠️ 图片 {i} 未找到 paragraph，跳过。")
#
#         # 删除临时文件
#         os.remove(temp_filename)
#
#     except Exception as e:
#         print(f"⚠️ shape {i} 处理失败: {e}")
#
# # ========== 保存结果 ==========
# gc.collect()
# doc.save(output_path)
# print(f"✅ 处理完成，结果保存为：{output_path}")









from openai import OpenAI
from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph
import base64, os, gc

# ========== 配置部分 ==========
from config_loader import get_openai_client

# 从配置文件读取 OpenAI 客户端配置
client = get_openai_client()

MODEL_NAME = "gpt-4o-mini"  # 支持图像输入的模型

doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy2.docx"
output_path = r"output_with_ocr_llm.docx"

# ========== 打开 Word 文件 ==========
doc = Document(doc_path)
print("inline_shapes:", len(doc.inline_shapes))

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
