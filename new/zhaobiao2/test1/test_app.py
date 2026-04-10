# from flask import Flask, request, render_template_string
# from werkzeug.utils import secure_filename
# import os
# from zhaobiao2.test1.app_copy2_4 import check_bid
#
# app = Flask(__name__)
#
# # 上传文件临时保存目录
# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 最大 50MB
#
# HTML_TEMPLATE = """
# <!doctype html>
# <html lang="zh-CN">
# <head>
#     <meta charset="utf-8">
#     <title>招标文件检查</title>
#     <style>
#         body { font-family: Arial, sans-serif; padding: 20px; }
#         table { border-collapse: collapse; width: 100%; margin-top: 20px; }
#         th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
#         th { background-color: #f2f2f2; }
#         tr:nth-child(even) { background-color: #f9f9f9; }
#     </style>
# </head>
# <body>
#     <h1>招标文件检查</h1>
#     <form method="post" enctype="multipart/form-data">
#         <label for="file">上传 Word 文件 (.doc 或 .docx)：</label><br>
#         <input type="file" id="file" name="file" accept=".doc,.docx" required>
#         <button type="submit">检查</button>
#     </form>
#
#     {% if results %}
#     <h2>检查结果</h2>
#     <table>
#         <tr>
#             <th>条款号</th>
#             <th>要求</th>
#             <th>结果</th>
#         </tr>
#         {% for r in results %}
#         <tr>
#             <td>{{ r['条款号'] }}</td>
#             <td>{{ r['要求'] }}</td>
#             <td>{{ r['结果'] }}</td>
#         </tr>
#         {% endfor %}
#     </table>
#     {% endif %}
# </body>
# </html>
# """
#
# @app.route("/", methods=["GET", "POST"])
# def index():
#     results = None
#     if request.method == "POST":
#         uploaded_file = request.files.get("file")
#         if uploaded_file:
#             filename = secure_filename(uploaded_file.filename)
#             file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#             uploaded_file.save(file_path)
#             try:
#                 results = check_bid(file_path)
#             except Exception as e:
#                 results = [{"条款号": "-", "要求": "错误", "结果": str(e)}]
#             finally:
#                 # 可选：检查完成后删除临时文件
#                 os.remove(file_path)
#     return render_template_string(HTML_TEMPLATE, results=results)
#
# if __name__ == "__main__":
#     app.run(debug=True)





from flask import Flask, request, render_template_string
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from io import BytesIO
from zhaobiao2.test1.app_copy2_4 import check_bid
from docx import Document
import os

app = Flask(__name__)

# 最大上传文件大小 100MB
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB

HTML_TEMPLATE = """
<!doctype html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <title>招标文件检查</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        table { border-collapse: collapse; width: 100%; margin-top: 20px; }
        th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        tr:nth-child(even) { background-color: #f9f9f9; }
    </style>
</head>
<body>
    <h1>招标文件检查</h1>
    <form method="post" enctype="multipart/form-data">
        <label for="file">上传 Word 文件 (.docx)：</label><br>
        <input type="file" id="file" name="file" accept=".docx" required>
        <button type="submit">检查</button>
    </form>

    {% if error %}
    <p style="color:red;">{{ error }}</p>
    {% endif %}

    {% if results %}
    <h2>检查结果</h2>
    <table>
        <tr>
            <th>条款号</th>
            <th>要求</th>
            <th>结果</th>
        </tr>
        {% for r in results %}
        <tr>
            <td>{{ r['条款号'] }}</td>
            <td>{{ r['要求'] }}</td>
            <td>{{ r['结果'] }}</td>
        </tr>
        {% endfor %}
    </table>
    {% endif %}
</body>
</html>
"""

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    return render_template_string(HTML_TEMPLATE, error="上传文件太大，超过 100MB 限制", results=None), 413

@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    error = None
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        if uploaded_file:
            filename = secure_filename(uploaded_file.filename)
            if not filename.lower().endswith(".docx"):
                error = "只支持 .docx 文件"
            else:
                try:
                    # 使用 BytesIO 在内存中打开 Word 文件
                    file_stream = BytesIO(uploaded_file.read())
                    # 读取 docx 文档内容
                    doc = Document(file_stream)

                    # ⚠️ 修改 check_bid 函数以支持传入 Document 对象
                    # 如果不想改 check_bid，可以先写入临时文件，再传路径
                    # 临时写法：
                    temp_path = f"temp_{filename}"
                    doc.save(temp_path)
                    results = check_bid(temp_path)
                    os.remove(temp_path)

                except Exception as e:
                    error = f"检查失败: {e}"

    return render_template_string(HTML_TEMPLATE, results=results, error=error)

if __name__ == "__main__":
    app.run(debug=True)
