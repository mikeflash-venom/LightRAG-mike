# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import os
# from werkzeug.utils import secure_filename
#
# # ✅ 引入你的算法文件
# # from app_copy2_4 import check_bid   # 这里改成你算法文件的文件名（不要.py后缀）
# from zhaobiao2.test1.app_copy2_4 import check_bid
#
# app = Flask(__name__)
# CORS(app)  # 允许跨域请求
#
# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
#
# @app.route("/upload", methods=["POST"])
# def upload_file():
#     if "file" not in request.files:
#         return jsonify({"error": "没有上传文件"}), 400
#
#     file = request.files["file"]
#     if file.filename == "":
#         return jsonify({"error": "文件名为空"}), 400
#
#     filename = secure_filename(file.filename)
#     filepath = os.path.join(UPLOAD_FOLDER, filename)
#     file.save(filepath)
#
#     try:
#         # ✅ 调用你的算法
#         raw_results = check_bid(filepath)
#
#         # ✅ 适配成前端需要的 JSON 格式
#         results = []
#         for r in raw_results:
#             result_text = r.get("结果", "")
#             if result_text.startswith("✅"):
#                 type_ = "success"
#                 icon = "check-circle"
#             elif result_text.startswith("❌"):
#                 type_ = "error"
#                 icon = "times-circle"
#             elif result_text.startswith("⚠️"):
#                 type_ = "warning"
#                 icon = "exclamation-triangle"
#             else:
#                 type_ = "info"
#                 icon = "info-circle"
#
#             results.append({
#                 "type": type_,
#                 "title": r.get("条款号", "-"),
#                 "description": f"{r.get('要求', '')} —— {result_text}",
#                 "location": "",  # 你算法里暂时没有明确页码，可以后续扩展
#                 "icon": icon
#             })
#
#         return jsonify({"results": results})
#
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
#
#
# if __name__ == "__main__":
#     app.run(debug=True, port=5000)



from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os
from zhaobiao2.test1.app_copy2_4 import check_bid

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ✅ 只在启动时初始化一次 LightRAG（由 check_bid 内部使用）
print("Flask 启动，LightRAG 仅初始化一次。")

@app.route("/")
def index():
    return """
    <h2>上传投标文件进行检查</h2>
    <form method="post" action="/check" enctype="multipart/form-data">
        <input type="file" name="file">
        <input type="submit" value="上传并检查">
    </form>
    """

@app.route("/check", methods=["POST"])
def check_file():
    if "file" not in request.files:
        return jsonify({"error": "未找到上传文件"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "文件名为空"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    try:
        results = check_bid(file_path)
        return jsonify({"result": results})
    except Exception as e:
        return jsonify({"result": f"❌ 检查失败: {e}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
