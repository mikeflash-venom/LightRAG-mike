# """
# 功能：遍历 .docx 中的 inline 图片，OCR 识别图片文字，
# 并在图片出现的同一段落、紧跟图片处插入识别文字（不覆盖图片）。
#
# 注意：仅处理 inline 图片（嵌入段落的图片）。对“浮动”或复杂锚定图片可能不能精确定位。
# """
#
# from docx import Document
# from paddleocr import PaddleOCR
# from PIL import Image
# import io
# import os
# import sys
#
# # 配置
# INPUT = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
# OUTPUT = "output_with_ocr.docx"
# TEMP_DIR = "tmp_doc_images"
# os.makedirs(TEMP_DIR, exist_ok=True)
#
# # 初始化 PaddleOCR（中文场景建议 lang='ch' / 多语混合用 'ch' 就行）
# ocr = PaddleOCR(use_angle_cls=True, lang='ch')  # 首次加载模型会比较慢
#
# # helper: 检查 run 中是否包含图片（pic 元素）
# def run_contains_picture(run):
#     # 直接查找 run 的 xml 元素中是否包含 picture 元素
#     # pic 命名空间通常是 http://schemas.openxmlformats.org/drawingml/2006/picture
#     try:
#         pics = run._r.xpath('.//pic:pic', namespaces={
#             'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture'
#         })
#         return len(pics) > 0
#     except Exception:
#         return False
#
# def extract_image_from_run(run, doc):
#     """
#     从 run 中提取图片 bytes（若存在多个图片，返回第一个）。
#     使用 doc.part.related_parts 通过 r:embed 获取 blob。
#     """
#     # 查找 blip 元素并取 r:embed 属性
#     blips = run._r.xpath('.//a:blip', namespaces={
#         'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
#     })
#     if not blips:
#         return None, None
#     blip = blips[0]
#     embed = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
#     if not embed:
#         return None, None
#     # 通过 embed id (rId...) 获取 image part
#     try:
#         part = doc.part.related_parts[embed]
#     except KeyError:
#         return None, None
#     return part.blob, embed
#
# def ocr_image_bytes(img_bytes):
#     img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
#     # PaddleOCR 允许直接传 image path 或 np.array; 这里用临时保存再识别以兼容
#     tmp_path = os.path.join(TEMP_DIR, "tmp_ocr_image.png")
#     img.save(tmp_path)
#     result = ocr.ocr(tmp_path, cls=True)
#     # result 结构： list(page)->list(lines)->(box, (text, score))
#     lines = []
#     if result and len(result) > 0:
#         # Paddle 返回可能的多个识别块，这里以行顺序拼接
#         for block in result:
#             for line in block:
#                 if len(line) >= 2 and isinstance(line[1], (list, tuple)):
#                     text = line[1][0]
#                 else:
#                     # 不同版本返回结构差异的兜底
#                     try:
#                         text = line[1]
#                     except:
#                         text = ""
#                 if text and text.strip():
#                     lines.append(text.strip())
#     return "\n".join(lines) if lines else ""
#
# def insert_text_after_run(paragraph, insert_after_run_idx, text, add_linebreak_before=True, label="[识别结果]"):
#     """
#     在 paragraph 中的第 insert_after_run_idx 个 run 之后插入文本（通过新增 run 实现）。
#     如果 add_linebreak_before 为 True，则在插入文本前先插入换行。
#     """
#     # 新增 run 会追加到段落末尾，如果希望“紧跟图片处”但图片不是最后一个 run，
#     # 我们仍然可以把段落中现有的文本切分并重新组织——为简单、稳妥起见，这里：
#     # - 如果图片所在 run 已经是段落最后一个 run，则直接 append 一个 run；
#     # - 否则我们仍append到段落末尾，但在插入文本前添加明显换行符，通常视觉上位于图片之后。
#     if add_linebreak_before:
#         content = f"\n{label}\n{text}\n"
#     else:
#         content = f"{label}\n{text}\n"
#     new_run = paragraph.add_run(content)
#     # 可设置格式，例如小号灰色
#     new_run.font.size = None  # 留给 Word 默认，或可以用 Pt(...) 设置
#     return new_run
#
# def process_docx(input_path, output_path):
#     doc = Document(input_path)
#     count = 0
#     # 遍历每个段落和 run 定位图片
#     for para in doc.paragraphs:
#         # pre-calc runs len because we'll be adding runs
#         runs = list(para.runs)
#         for idx, run in enumerate(runs):
#             if run_contains_picture(run):
#                 img_bytes, embed_id = extract_image_from_run(run, doc)
#                 if not img_bytes:
#                     print("⚠️ 未能提取图片 bytes，跳过此图片。")
#                     continue
#                 # OCR
#                 text = ocr_image_bytes(img_bytes)
#                 if not text:
#                     text = "(未识别到文字)"
#                 # 插入文字（紧跟图片）
#                 insert_text_after_run(para, idx, text, add_linebreak_before=True, label="[识别结果]")
#                 count += 1
#                 print(f"✅ 处理图片 embed={embed_id}，识别到 {len(text.splitlines())} 行文本。")
#     doc.save(output_path)
#     print(f"\n处理完成，总共处理图片：{count} 。结果已保存到：{output_path}")
#
# if __name__ == "__main__":
#     in_doc = INPUT
#     out_doc = OUTPUT
#     if len(sys.argv) >= 2:
#         in_doc = sys.argv[1]
#     if len(sys.argv) >= 3:
#         out_doc = sys.argv[2]
#     print(f"输入：{in_doc}  输出：{out_doc}")
#     process_docx(in_doc, out_doc)




# from docx import Document
#
# doc = Document("F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx")
# print("inline_shapes:", len(doc.inline_shapes))
#
# for i, shape in enumerate(doc.inline_shapes):
#     print(f"shape {i}: width={shape.width}, height={shape.height}")


# from docx import Document
# from docx.shared import Pt
# from PIL import Image
# from io import BytesIO
# from paddleocr import PaddleOCR
#
# # 初始化 OCR（中文+英文，CPU）
# # ocr = PaddleOCR(use_angle_cls=True, lang='ch', rec=True)
# ocr = PaddleOCR(use_textline_orientation=True, lang='ch')
#
# # 输入输出文件
# input_docx = r"F:\Ubuntu\招标\zhao\投标文件6.4_copy.docx"
# output_docx = r"output_with_ocr.docx"
#
# # 打开 Word 文档
# doc = Document(input_docx)
#
# # 遍历所有内嵌图片
# for i, shape in enumerate(doc.inline_shapes):
#     try:
#         image_bytes = shape.image.blob
#         img = Image.open(BytesIO(image_bytes)).convert("RGB")
#
#         # OCR 识别
#         result = ocr.ocr(img)
#         text_lines = []
#         for line in result:
#             for word_info in line:
#                 text_lines.append(word_info[-1][0])
#         recognized_text = "\n".join(text_lines)
#
#         # 在图片下方插入识别文字
#         para = doc.paragraphs[shape._inline.graphic.graphicData.pic.nvPicPr.cNvPr.id]
#         new_para = doc.add_paragraph()
#         new_para.add_run(recognized_text).font.size = Pt(10)
#     except Exception as e:
#         print(f"shape {i} 处理失败: {e}")
#
# # 保存新文档
# doc.save(output_docx)
# print(f"处理完成，总共处理图片：{len(doc.inline_shapes)} 。结果已保存到：{output_docx}")




# from docx import Document
# import zipfile
# import os
# import shutil
#
# docx_path = "F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# output_dir = "extracted_images"
#
# # 用 zipfile 方式读取 docx 内部结构
# with zipfile.ZipFile(docx_path, 'r') as zip_ref:
#     zip_ref.extractall("temp_docx")
#
# media_dir = os.path.join("temp_docx", "word", "media")
# if os.path.exists(media_dir):
#     os.makedirs(output_dir, exist_ok=True)
#     for filename in os.listdir(media_dir):
#         shutil.copy(os.path.join(media_dir, filename), os.path.join(output_dir, filename))
#     print(f"✅ 提取完成，共 {len(os.listdir(media_dir))} 张图片。")
# else:
#     print("⚠️ 没找到图片文件夹。")




from paddleocr import PaddleOCR
import os

# 初始化 OCR
ocr = PaddleOCR(lang='ch', use_textline_orientation=True)

# 读取刚刚提取的图片目录
input_dir = "extracted_images"
# input_dir = "F:/Ubuntu/招标/zhao/投标文件6.4_copy2.docx"
results = []


for i, filename in enumerate(sorted(os.listdir(input_dir))):
    img_path = os.path.join(input_dir, filename)
    # result = ocr.ocr(img_path, cls=True)
    result = ocr.predict(img_path)

    # 提取文字部分
    text_lines = []
    for line in result[0]:
        text_lines.append(line[1][0])

    full_text = "\n".join(text_lines)
    results.append((filename, full_text))
    print(f"🟢 识别完成 {i+1}/{len(os.listdir(input_dir))}: {filename}")

# 把结果写入一个 txt 文件方便查看
with open("ocr_results.txt", "w", encoding="utf-8") as f:
    for filename, text in results:
        f.write(f"【{filename}】\n{text}\n\n")

print("✅ OCR 识别完成，结果已保存到 ocr_results.txt")