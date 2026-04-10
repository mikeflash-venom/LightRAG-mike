from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import os
import re
import json
import hashlib
from difflib import SequenceMatcher
from zhaobiao2.test.lightrag_api_zhaobiao1 import rag, QueryParam
from zhaobiao2.test.lightrag_api_zhaobiao2 import rag as my_rag, QueryParam as MyQueryParam
from zhaobiao2.test.lightrag_api_zhaobiao3 import rag as my_rag3, QueryParam as MyQueryParam3

app = Flask(__name__)
CORS(app)  # 允许跨域请求
UPLOAD_FOLDER = '../../uploads'  # 相对于 zhaobiao2/test1 的路径
STATIC_FOLDER = 'static'        # 相对于 zhaobiao2/test1 的路径
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 提供根路径，加载 index.html
@app.route('/')
def serve_index():
    return send_from_directory(STATIC_FOLDER, 'index.html')

# 提供静态文件
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(STATIC_FOLDER, filename)

# 模拟 markdown_json_to_list
def markdown_json_to_list(md_text: str):
    match = re.search(r"```json\s*(.*?)\s*```", md_text, re.DOTALL)
    if not match:
        return [{"要求": line.strip()} for line in md_text.splitlines() if line.strip()]
    json_str = match.group(1).strip()
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return [{"要求": line.strip()} for line in md_text.splitlines() if line.strip()]

# 获取条款要求
def get_catalog_from_knowledge_tiaokuan():
    query = (
        "评标办法中，投标文件初步评审标准所有内容是什么？请从《评标办法》中提取【投标文件初步评审标准】。"
        "请返回完整的表格或清单，不要省略或改写。"
        "必须包含最高投标限价，如果有数值请写在 '数值限制' 字段里，必须是数字。"
        "不要输出仅存在于《投标文件格式目录》中的项目，例如 '联合体协议书'、'联合体主办方证明书' 等。"
        "⚠️ 只保留评标办法明确规定的条款，不要输出仅存在于投标文件目录中的内容。"
    )
    response = rag.query(query, param=QueryParam(mode="mix", top_k=200))
    try:
        res = markdown_json_to_list(response)
    except Exception:
        res = [{"要求": line.strip()} for line in response.splitlines() if line.strip()]

    cleaned_res = []
    for item in res:
        if isinstance(item, dict):
            要求 = item.get("要求", "").replace("\n", "").strip()
            match = re.search(r"(?:最高投标限价)[^\d]*(\d+(?:,\d{3})*(?:\.\d+)?)", 要求)
            if match:
                item["数值限制"] = float(match.group(1).replace(",", ""))
            elif str(item.get("数值限制", "")).isdigit():
                item["数值限制"] = float(item["数值限制"])
            cleaned_res.append(item)

    shangwu_items = get_catalog_from_knowledge_shangwu()
    if shangwu_items:
        for i, item in enumerate(shangwu_items, start=1):
            cleaned_res.append({"条款号": f"商务标-{i}", "要求": item})

    jishu_items = get_catalog_from_knowledge_jishu()
    if jishu_items:
        for i, item in enumerate(jishu_items, start=1):
            cleaned_res.append({"条款号": f"技术标-{i}", "要求": item})

    return cleaned_res

# 获取商务标评分项
def get_catalog_from_knowledge_shangwu():
    query = "评标办法的 商务标详细评审标准内容中评分项目有哪些？只需要评分项名称"
    response = my_rag.query(query, param=MyQueryParam(mode="mix", top_k=200))
    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        if re.match(r"^\d+[\.\、]", line):
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)
    return cleaned_items

# 获取技术标评分项
def get_catalog_from_knowledge_jishu():
    query = "评标办法的 技术标详细评审标准内容中评分项目有哪些？？只需要评分项名称"
    response = my_rag3.query(query, param=MyQueryParam3(mode="mix", top_k=200))
    cleaned_items = []
    for line in response.splitlines():
        line = line.strip()
        if re.match(r"^\d+[\.\、]", line):
            item = re.sub(r"^\d+[\.\、]\s*", "", line)
            cleaned_items.append(item)
    return cleaned_items

# 获取目录
def get_catalog_from_knowledge_base():
    query = "投标文件格式的目录所有内容是什么？"
    try:
        result = subprocess.run(
            ["python", "../test/lightrag_api_zhaobiao.py", "--query", query],
            capture_output=True,
            text=True,
            encoding="gbk",
            errors="ignore"
        )
        response = result.stdout
        catalog_lines = [line.strip() for line in response.splitlines() if line.strip() and re.match(r'^\d+\.\s*\S+', line)]
        catalog = [re.sub(r'^\d+\.\s*(?:\*\*(.*?)\*\*|(.*?))(?:\s*\(.*\))?$', r'\1\2', line) for line in catalog_lines]
        return catalog
    except Exception as e:
        return ["投标函", "法定代表人身份证明", "授权委托书", "投标报价表", "技术方案", "商务条款响应表"]

# 解析 .docx 文件
def read_docx(file_path):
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
            for row in block.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    row_str = "\t".join(row_text)
                    row_hash = hashlib.md5(row_str.encode("utf-8", errors="ignore")).hexdigest()
                    if row_hash not in seen_hashes:
                        seen_hashes.add(row_hash)
                        full_text.append(row_str)
    return "\n".join(full_text)

def iter_block_items(parent):
    parent_elm = parent.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)

# API 路由
@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "未上传文件"}), 400
    file = request.files['file']
    if not file.filename.endswith('.docx'):
        return jsonify({"error": "仅支持 .docx 文件"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    try:
        text = read_docx(file_path)
        os.remove(file_path)  # 删除临时文件
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": f"文件解析失败: {str(e)}"}), 500

@app.route('/api/catalog', methods=['GET'])
def get_catalog():
    try:
        catalog = get_catalog_from_knowledge_base()
        return jsonify({"catalog": catalog})
    except Exception as e:
        return jsonify({"error": f"获取目录失败: {str(e)}"}), 500

@app.route('/api/requirements', methods=['GET'])
def get_requirements():
    try:
        requirements = get_catalog_from_knowledge_tiaokuan()
        return jsonify({"requirements": requirements})
    except Exception as e:
        return jsonify({"error": f"获取条款失败: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

