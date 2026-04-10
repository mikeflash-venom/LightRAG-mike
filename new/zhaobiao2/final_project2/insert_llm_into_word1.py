# from docx import Document
# from docx.oxml.table import CT_Tbl
# from docx.oxml.text.paragraph import CT_P
# from docx.table import Table
# from docx.text.paragraph import Paragraph
# import hashlib
# from difflib import SequenceMatcher
# import re
#
#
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
#             table_text = ["=== 表格开始 ==="]
#             # 提取表格前的标题作为上下文
#             prev_para = None
#             for element in doc.element.body:
#                 if isinstance(element, CT_P):
#                     prev_para = Paragraph(element, doc).text.strip()
#                 if element is block._element:
#                     break
#             if prev_para:
#                 table_text.append(f"表格标题: {prev_para}")
#             # 提取表格内容，保留所有单元格
#             for row_idx, row in enumerate(block.rows):
#                 row_text = []
#                 for cell in row.cells:
#                     # 合并单元格内的所有段落
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     cell_text = re.sub(r'\s+', ' ', cell_text).strip()  # 清理多余空格
#                     row_text.append(cell_text if cell_text else "[空]")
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
#     # print('full_text==========================', full_text)
#     print("all_paragraphs===========", [p.text.strip() for p in doc.paragraphs if p.text.strip()][:50])
#     print("all_tables===========", [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows][:10])
#     return "\n".join(full_text)
#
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
# import os
# # input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
# # output_dir = r'.\output\folder5'
# # out = read_docx(input_dir)
# # print(out)
#
#
#
#
# from docx import Document
#
# def save_text_to_word(text, output_path):
#     """将纯文本保存为 Word 文件，保留换行"""
#     doc = Document()
#     for line in text.split("\n"):
#         doc.add_paragraph(line)
#     doc.save(output_path)
#     print(f"✅ 已保存到：{output_path}")
#
# # 使用示例
# input_dir = r'F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx'
# output_path = r'.\output\folder5\提取文本.docx'
#
# out = read_docx(input_dir)
# save_text_to_word(out, output_path)





import os
import re
import base64
import hashlib
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
from openai import OpenAI

# ======================
# ✅ 初始化 OpenAI 客户端
# ======================
client = OpenAI(
    api_key="YOUR_API_KEY",  # ← 替换成你的实际 key
    base_url="https://api.agicto.cn/v1"
)


# ======================
# ✅ 图片识别函数
# ======================
def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def recognize_image(image_path):
    """使用 OpenAI 识别图片"""
    try:
        base64_image = image_to_base64(image_path)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "请识别图片中的文字或描述图片内容（中文输出）。"},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                    ]
                }
            ],
            max_tokens=300,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"图片识别失败: {e}")
        return "图片识别失败"


# ======================
# ✅ 工具函数：遍历段落和表格
# ======================
def iter_block_items(parent):
    """迭代 Word 文档中的段落和表格"""
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


# ======================
# ✅ 主函数：只处理指定章节
# ======================
def extract_and_recognize_images_in_section(doc_path, output_dir, target_section="3、法定代表人身份证明书"):
    doc = Document(doc_path)
    new_doc = Document()

    image_dir = os.path.join(output_dir, "images")
    os.makedirs(image_dir, exist_ok=True)

    image_count = 0
    in_target_section = False  # 是否在目标章节中

    for block in iter_block_items(doc):
        # ========== 段落 ==========
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue

            # 检测章节开始
            if target_section in text:
                in_target_section = True
                new_doc.add_paragraph(f"【进入章节】{text}")
                continue

            # 检测章节结束（遇到下一个编号开头的标题，如“4、”）
            if in_target_section and re.match(r"^\d+、", text) and not text.startswith("3、"):
                in_target_section = False
                new_doc.add_paragraph("【章节结束】")
                continue

            # 无论是否在章节中，都复制段落内容
            new_doc.add_paragraph(text)

            # 如果在目标章节中，则处理图片
            if in_target_section:
                for run in block.runs:
                    drawing_elements = run._element.xpath(".//w:drawing")
                    for drawing in drawing_elements:
                        blip_elements = drawing.xpath(".//a:blip")
                        for blip in blip_elements:
                            image_rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                            if image_rid and image_rid in doc.part.related_parts:
                                image_part = doc.part.related_parts[image_rid]
                                image_data = image_part.blob

                                image_path = os.path.join(image_dir, f"image_{image_count}.png")
                                with open(image_path, "wb") as f:
                                    f.write(image_data)

                                print(f"📸 正在识别第 {image_count} 张图片...")
                                text_result = recognize_image(image_path)
                                print(f"✅ 图片 {image_count} 识别结果：{text_result}")

                                new_doc.add_paragraph(f"[图片 {image_count} 识别结果]: {text_result}")
                                image_count += 1

        # ========== 表格 ==========
        elif isinstance(block, Table):
            # 如果在目标章节中，保留表格文本
            if in_target_section:
                new_doc.add_paragraph("=== 表格开始 ===")
                for row in block.rows:
                    cells = [re.sub(r"\s+", " ", c.text.strip()) for c in row.cells]
                    if any(cells):
                        new_doc.add_paragraph(" | ".join(cells))
                new_doc.add_paragraph("=== 表格结束 ===")

    # 保存新文档
    output_path = os.path.join(output_dir, f"processed_{os.path.basename(doc_path)}")
    new_doc.save(output_path)
    print(f"\n✅ 已保存新文档：{output_path}")
    print(f"📂 图片共识别 {image_count} 张，保存在：{image_dir}")


# ======================
# ✅ 执行
# ======================
if __name__ == "__main__":
    input_path = r"F:\Ubuntu\招标\zhao\投标文件6.4_copy2.docx"
    output_dir = r".\output\folder6"
    os.makedirs(output_dir, exist_ok=True)

    extract_and_recognize_images_in_section(input_path, output_dir)
