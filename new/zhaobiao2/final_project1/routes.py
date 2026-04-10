from flask import request, render_template
from werkzeug.utils import secure_filename
from io import BytesIO
from docx import Document
from check_bid import check_bid
import os
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_routes(app):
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
                    logger.warning(f"上传文件格式错误: {filename}")
                else:
                    try:
                        temp_dir = "temp_uploads"
                        os.makedirs(temp_dir, exist_ok=True)
                        temp_path = os.path.join(temp_dir, f"temp_{filename}")

                        file_stream = BytesIO(uploaded_file.read())
                        doc = Document(file_stream)
                        doc.save(temp_path)
                        results = check_bid(temp_path)
                        os.remove(temp_path)
                        logger.info(f"文件 {filename} 检查完成")
                    except Exception as e:
                        error = f"检查失败: {e}"
                        logger.error(f"检查文件 {filename} 失败: {e}")
                    finally:
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
        return render_template('template.html', results=results, error=error, now=datetime.now())