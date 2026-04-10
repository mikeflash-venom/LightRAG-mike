#
from docx import Document
# def read_docx(file_path):
#     from docx.oxml.table import CT_Tbl
#     from docx.table import _Cell, Table
#     from docx.text.paragraph import Paragraph
#
#     doc = Document(file_path)
#     full_text = []
#
#     for block in doc.element.body:
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 full_text.append(para_text)
#         elif isinstance(block, CT_Tbl):
#             table = Table(block, doc)
#             for row in table.rows:
#                 for cell in row.cells:
#                     cell_text = [p.text.strip() for p in cell.paragraphs if p.text.strip()]
#                     full_text.extend(cell_text)
#
#     full_text = [text for text in full_text if text]
#     print("读取到的全文:", "\n".join(full_text))  # 打印完整文本
#     return "\n".join(full_text)
#
# # 测试
# file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
# text = read_docx(file_path)


# def check_bid(file_path, catalog):
#     print(f"检查投标文件: {file_path}")
#     text = read_docx(file_path)
#     sections = split_by_catalog(text, catalog)
#     print("sections===", sections)
#     full_text = "\n".join(sections.values())
#     results = []
#
#     for req in BID_REQUIREMENTS:
#         条款号 = req.get("条款号", "-")
#         要求 = req.get("要求", "")
#         数值限制 = req.get("数值限制", None)
#         格式检查 = req.get("格式检查", None)
#
#         if 数值限制 is not None:
#             bid_amount = extract_bid_amount(full_text)
#             status = "❌ 未找到投标总报价" if bid_amount is None else \
#                      f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}" if bid_amount > 数值限制 else \
#                      "✅ 符合要求"
#         else:
#             status = check_with_llm(要求, full_text, 格式检查)
#
#         if status.startswith("❌"):
#             results.append({
#                 "条款号": 条款号,
#                 "要求": 要求,
#                 "结果": status
#             })
#
#     return results

# def read_docx(file_path):
#     doc = Document(file_path)
#     full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
#     # print("读取到的全文:", "\n".join(full_text)[:500])  # 打印前500字符检查
#     return "\n".join(full_text)



# =============================================================================
# from docx import Document
# from docx.oxml.table import CT_Tbl
# from docx.table import _Cell, Table
# from docx.text.paragraph import Paragraph
# import hashlib
#
# def read_docx(file_path):
#     """读取 Word 文件，包括表格内容，处理乱码和重复"""
#     doc = Document(file_path)
#     full_text = []
#     seen_hashes = set()  # 用于去重
#
#     for block in doc.element.body:
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 # 使用哈希去重，防止相似内容重复
#                 text_hash = hashlib.md5(para_text.encode('utf-8')).hexdigest()
#                 if text_hash not in seen_hashes:
#                     seen_hashes.add(text_hash)
#                     full_text.append(para_text)
#         elif isinstance(block, CT_Tbl):
#             table = Table(block, doc)
#             for row in table.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     # 提取所有段落并连接
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     if cell_text:
#                         row_text.append(cell_text)
#                 if row_text:
#                     row_str = "\t".join(row_text)
#                     row_hash = hashlib.md5(row_str.encode('utf-8')).hexdigest()
#                     if row_hash not in seen_hashes:
#                         seen_hashes.add(row_hash)
#                         full_text.append(row_str)
#
#     full_text = [text.encode('utf-8', errors='ignore').decode('utf-8') for text in full_text]
#     print("读取到的全文:", "\n".join(full_text))  # 打印完整文本
#     return "\n".join(full_text)
# =============================================================================


# def read_docx1(file_path):
#     """读取 Word 文件，提取所有内容（包括表格和段落）"""
#     doc = Document(file_path)
#     full_text = []
#
#     for block in doc.element.body:
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:  # 只添加非空段落
#                 full_text.append(para_text)
#         elif isinstance(block, CT_Tbl):
#             table = Table(block, doc)
#             for row in table.rows:
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     if cell_text:
#                         row_text.append(cell_text)
#                 if row_text:
#                     full_text.append("\t".join(row_text))  # 表格行用制表符分隔
#
#     # 转换为 UTF-8 处理乱码
#     full_text = [text.encode('utf-8', errors='ignore').decode('utf-8') for text in full_text]
#     print("读取到的全文:", "\n".join(full_text))  # 打印完整文本
#     return "\n".join(full_text)
#
#
# def read_docx(file_path):
#     """读取 Word 文件，提取所有内容（包括段落和表格）"""
#     doc = Document(file_path)
#     full_text = []
#
#     for i, block in enumerate(doc.element.body):
#         if isinstance(block, Paragraph):
#             para_text = block.text.strip()
#             if para_text:
#                 print(f"Paragraph {i}: {para_text}")
#                 full_text.append(para_text)
#         elif isinstance(block, CT_Tbl):
#             print(f"Table {i}: Found table")
#             table = Table(block, doc)
#             for j, row in enumerate(table.rows):
#                 row_text = []
#                 for cell in row.cells:
#                     cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
#                     if cell_text:
#                         row_text.append(cell_text)
#                 if row_text:
#                     joined_text = "\t".join(row_text)  # 单独处理制表符连接
#                     table_row = f"Table Row {j}: {joined_text}"
#                     print(f"  {table_row}")
#                     full_text.append(table_row)
#
#     full_text = [text.encode('utf-8', errors='ignore').decode('utf-8') for text in full_text]
#     print("读取到的全文:", "\n".join(full_text))
#     return "\n".join(full_text)


# -------------------- 运行示例 --------------------
# if __name__ == "__main__":
#     catalog = [
#         "1、投标承诺书","2、设计费用清单","3、法定代表人身份证明书",
#         "4、法定代表人授权委托书","5、联合体协议书","6、联合体主办方证明书",
#         "7、投标人概况","8、投标人近年财务状况表","9、投标人类似业绩表",
#         "10、投标人近年发生的诉讼及仲裁情况","11、项目负责人",
#         "12、主要专业设计负责人","13、其他人员汇总表",
#         "14、设计质量、进度、后期服务保证措施","15、其他相关资料"
#     ]
#
#     file_path = "F:\\Ubuntu\\招标\\zhao\\zhaobiao\\商务标\\测试.docx"
#
#     text = read_docx(file_path)
#     print(text)
#     # sections = split_by_catalog(text, catalog)








from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import hashlib


def iter_block_items(parent):
    """
    迭代 Word 文档中的段落和表格
    """
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)


def read_docx(file_path):
    doc = Document(file_path)
    full_text = []
    seen_hashes = set()

    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            para_text = block.text.strip()
            if para_text:
                text_hash = hashlib.md5(para_text.encode("utf-8")).hexdigest()
                if text_hash not in seen_hashes:
                    seen_hashes.add(text_hash)
                    full_text.append(para_text)
        elif isinstance(block, Table):
            for row in block.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = " ".join(
                        p.text.strip() for p in cell.paragraphs if p.text.strip()
                    )
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    row_str = "\t".join(row_text)
                    row_hash = hashlib.md5(row_str.encode("utf-8")).hexdigest()
                    if row_hash not in seen_hashes:
                        seen_hashes.add(row_hash)
                        full_text.append(row_str)

    return "\n".join(full_text)


if __name__ == "__main__":
    file_path = r"F:\Ubuntu\招标\zhao\zhaobiao\商务标\测试.docx"
    text = read_docx(file_path)
    print("读取到的全文:\n", text)


