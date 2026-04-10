from flask import request, render_template
from werkzeug.utils import secure_filename
from io import BytesIO
from docx import Document
from check_bid import check_bid,check_bid1
import os
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# def init_routes(app):
#     @app.route("/", methods=["GET", "POST"])
#     def index():
#         results = None
#         error = None
#         if request.method == "POST":
#             uploaded_file = request.files.get("file")
#             if uploaded_file:
#                 filename = secure_filename(uploaded_file.filename)
#                 if not filename.lower().endswith(".docx"):
#                     error = "只支持 .docx 文件"
#                     logger.warning(f"上传文件格式错误: {filename}")
#                 else:
#                     try:
#                         temp_dir = "temp_uploads"
#                         os.makedirs(temp_dir, exist_ok=True)
#                         temp_path = os.path.join(temp_dir, f"temp_{filename}")
#
#                         file_stream = BytesIO(uploaded_file.read())
#                         doc = Document(file_stream)
#                         doc.save(temp_path)
#                         results = check_bid(temp_path)
#                         os.remove(temp_path)
#                         logger.info(f"文件 {filename} 检查完成")
#                     except Exception as e:
#                         error = f"检查失败: {e}"
#                         logger.error(f"检查文件 {filename} 失败: {e}")
#                     finally:
#                         if os.path.exists(temp_path):
#                             os.remove(temp_path)
#         return render_template('template.html', results=results, error=error, now=datetime.now())


def init_routes1(app):
    @app.route("/", methods=["GET", "POST"])
    def index():
        results = None
        error = None

        if request.method == "POST":
            uploaded_file_docx = request.files.get("file_docx")
            uploaded_file_extra = request.files.get("file_extra")

            if not uploaded_file_docx or not uploaded_file_extra:
                error = "请同时上传投标文件（.docx）和补充文件（.docx 或 .pdf）"
            else:
                filename_docx = secure_filename(uploaded_file_docx.filename)
                filename_extra = secure_filename(uploaded_file_extra.filename)

                if not (filename_docx.lower().endswith(".docx") or filename_extra.lower().endswith(".pdf")):
                    error = "投标文件必须是 .docx 格式 或 .pdf 格式"
                    app.logger.warning(f"上传文件格式错误: {filename_docx}")
                elif not (filename_extra.lower().endswith(".docx") or filename_extra.lower().endswith(".pdf")):
                    error = "补充文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"上传文件格式错误: {filename_extra}")
                else:
                    try:
                        temp_dir = "temp_uploads"
                        os.makedirs(temp_dir, exist_ok=True)

                        # 保存 docx 文件
                        temp_path_docx = os.path.join(temp_dir, f"temp_{filename_docx}")
                        file_stream_docx = BytesIO(uploaded_file_docx.read())
                        doc = Document(file_stream_docx)
                        doc.save(temp_path_docx)

                        # 保存 extra 文件
                        temp_path_extra = os.path.join(temp_dir, f"temp_{filename_extra}")
                        uploaded_file_extra.save(temp_path_extra)

                        # 调用 check_bid，传两个文件路径
                        results = check_bid(temp_path_docx, temp_path_extra)
                        app.logger.info(f"文件 {filename_docx}, {filename_extra} 检查完成")

                    except Exception as e:
                        error = f"检查失败: {e}"
                        app.logger.error(f"检查文件失败: {e}")

                    finally:
                        # 清理临时文件
                        for f in [locals().get("temp_path_docx"), locals().get("temp_path_extra")]:
                            if f and os.path.exists(f):
                                os.remove(f)

        return render_template("template.html", results=results, error=error, now=datetime.now())



from utils import read_docx
from test1 import read_file

def init_routes2(app):
    @app.route("/", methods=["GET", "POST"])
    def index():
        results = []
        error = None

        if request.method == "POST":
            uploaded_file_docx = request.files.get("file_docx")
            uploaded_file_extra = request.files.get("file_extra")

            if not uploaded_file_docx or not uploaded_file_extra:
                error = "请同时上传投标文件（.docx 或 .pdf）和补充文件（.docx 或 .pdf）"
            else:
                filename_docx = secure_filename(uploaded_file_docx.filename)
                filename_extra = secure_filename(uploaded_file_extra.filename)
                app.logger.info(f"接收到的补充文件名: {filename_extra}")

                # 格式检查
                # 投标文件检查
                if not filename_docx or not filename_docx.lower().endswith((".docx", ".pdf")):
                    error = "投标文件必须是 .docx 或 .pdf 格式"

                    app.logger.warning(f"投标文件格式错误: {filename_docx}")

                # 补充文件检查
                elif not filename_extra or not filename_extra.lower().endswith((".docx", ".pdf")):
                    error = "补充文件必须是 .docx 或 .pdf 格式"
                    app.logger.info(f"接收到的补充文件名: {filename_extra}")
                    app.logger.warning(f"补充文件格式错误: {filename_extra}")

                else:
                    try:
                        # 创建临时目录
                        temp_dir = "./temp_uploads"
                        os.makedirs(temp_dir, exist_ok=True)

                        # 保存文件
                        temp_path_docx = os.path.join(temp_dir, f"temp_{filename_docx}")
                        uploaded_file_docx.save(temp_path_docx)

                        temp_path_extra = os.path.join(temp_dir, f"temp_{filename_extra}")
                        uploaded_file_extra.save(temp_path_extra)

                        app.logger.info(f"接收到的补充文件名: {filename_extra}")

                        # 分别分析文件
                        if filename_docx.lower().endswith(".docx"):
                            results_docx = read_docx(temp_path_docx)

                        else:
                            results_docx = read_file(temp_path_docx)

                        # if filename_extra.lower().endswith(".docx"):
                        #     results_extra = temp_path_extra # 传路径
                        # else:
                        #     results_extra = temp_path_extra  # 传路径





                        # if filename_extra.lower().endswith(".docx"):
                        #     results_extra = read_docx(temp_path_extra)
                        # else:
                        #     results_extra = read_file(temp_path_extra)
                            # print('results_docx=================', results_extra)


                        # 调用 check_bid，传两个文件路径
                        results = check_bid(results_docx, temp_path_extra, filename_extra)
                        app.logger.info(f"文件 {filename_docx}, {filename_extra} 检查完成")

                    except Exception as e:
                        error = f"检查失败: {e}"
                        app.logger.error(f"检查文件失败: {e}")

                    finally:
                        # 清理临时文件
                        for f in [locals().get("temp_path_docx"), locals().get("temp_path_extra")]:
                            if f and os.path.exists(f):
                                os.remove(f)

        return render_template("template.html", results=results, error=error, now=datetime.now())




from utils import read_docx
from test1 import read_file
from flask import request, render_template
from werkzeug.utils import secure_filename
from datetime import datetime
import os

def init_routes11111111(app):
    @app.route("/", methods=["GET", "POST"])
    def index():
        results = []
        error = None

        if request.method == "POST":
            uploaded_file_docx = request.files.get("file_docx")
            uploaded_file_extra = request.files.get("file_extra")

            if not uploaded_file_docx or not uploaded_file_extra:
                error = "请同时上传投标文件（.docx 或 .pdf）和补充文件（.docx 或 .pdf）"
            else:
                # 获取原始文件名
                filename_docx = secure_filename(uploaded_file_docx.filename or "")
                filename_extra = secure_filename(uploaded_file_extra.filename or "")

                # ---- 自动补后缀逻辑 ----
                if not filename_docx.lower().endswith((".docx", ".pdf")):
                    if uploaded_file_docx.mimetype == "application/pdf":
                        filename_docx += ".pdf"
                    elif uploaded_file_docx.mimetype in [
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        "application/msword"
                    ]:
                        filename_docx += ".docx"

                if not filename_extra.lower().endswith((".docx", ".pdf")):
                    if uploaded_file_extra.mimetype == "application/pdf":
                        filename_extra += ".pdf"
                    elif uploaded_file_extra.mimetype in [
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        "application/msword"
                    ]:
                        filename_extra += ".docx"

                app.logger.info(f"投标文件名: {filename_docx}, 补充文件名: {filename_extra}")

                # ---- 格式检查 ----
                if not filename_docx.lower().endswith((".docx", ".pdf")):
                    error = "投标文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"投标文件格式错误: {filename_docx}")

                elif not filename_extra.lower().endswith((".docx", ".pdf")):
                    error = "补充文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"补充文件格式错误: {filename_extra}")

                else:
                    try:
                        # 创建临时目录
                        temp_dir = "./temp_uploads"
                        os.makedirs(temp_dir, exist_ok=True)

                        # 保存文件
                        temp_path_docx = os.path.join(temp_dir, f"temp_{filename_docx}")
                        uploaded_file_docx.save(temp_path_docx)

                        temp_path_extra = os.path.join(temp_dir, f"temp_{filename_extra}")
                        uploaded_file_extra.save(temp_path_extra)

                        # 分别分析文件
                        if filename_docx.lower().endswith(".docx"):
                            results_docx = read_docx(temp_path_docx)
                        else:
                            results_docx = read_file(temp_path_docx)

                        # 补充文件不需要提前解析，直接传路径
                        results = check_bid(results_docx, temp_path_extra, filename_extra)
                        app.logger.info(f"文件 {filename_docx}, {filename_extra} 检查完成")

                    except Exception as e:
                        error = f"检查失败: {e}"
                        app.logger.error(f"检查文件失败: {e}")

                    finally:
                        # 清理临时文件
                        for f in [locals().get("temp_path_docx"), locals().get("temp_path_extra")]:
                            if f and os.path.exists(f):
                                os.remove(f)

        return render_template("template.html", results=results, error=error, now=datetime.now())




import os
from flask import request, render_template
from werkzeug.utils import secure_filename
from datetime import datetime
from insert_llm_into_word import main

def init_routes222222(app):
    @app.route("/", methods=["GET", "POST"])
    def index():
        results = []
        error = None
        print('**************')
        if request.method == "POST":
            uploaded_file_docx = request.files.get("file_docx")
            uploaded_file_extra = request.files.get("file_extra")  # 可选

            # ---- 必填文件检查 ----
            if not uploaded_file_docx:
                error = "请上传投标文件（.docx 或 .pdf）"
            else:
                # 安全初始化
                filename_docx = secure_filename(uploaded_file_docx.filename or "")
                filename_extra = ""  # 初始化为空字符串，避免 None 报错

                # ---- 自动补后缀逻辑 ----
                if not filename_docx.lower().endswith((".docx", ".pdf")):
                    if uploaded_file_docx.mimetype == "application/pdf":
                        filename_docx += ".pdf"
                    elif uploaded_file_docx.mimetype in [
                        "application/vnd .openxmlformats-officedocument.wordprocessingml.document",
                        "application/msword"
                    ]:
                        filename_docx += ".docx"

                if uploaded_file_extra:
                    filename_extra = secure_filename(uploaded_file_extra.filename or "")
                    if not filename_extra.lower().endswith((".docx", ".pdf")):
                        if uploaded_file_extra.mimetype == "application/pdf":
                            filename_extra += ".pdf"
                        elif uploaded_file_extra.mimetype in [
                            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            "application/msword"
                        ]:
                            filename_extra += ".docx"

                app.logger.info(f"投标文件名: {filename_docx}, 补充文件名: {filename_extra or '未上传'}")

                # ---- 格式检查 ----
                if not filename_docx.lower().endswith((".docx", ".pdf")):
                    error = "投标文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"投标文件格式错误: {filename_docx}")
                elif uploaded_file_extra and filename_extra and not filename_extra.lower().endswith((".docx", ".pdf")):
                    error = "补充文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"补充文件格式错误: {filename_extra}")
                else:
                    temp_dir = "./temp_uploads"
                    os.makedirs(temp_dir, exist_ok=True)

                    temp_path_docx = os.path.join(temp_dir, f"temp_{filename_docx}")
                    temp_path_extra = os.path.join(temp_dir, f"temp_{filename_extra}") if uploaded_file_extra else None
                    print('temp_path_docx------', temp_path_docx)

                    # try:
                    #     # ---- 保存文件 ----
                    #     uploaded_file_docx.save(temp_path_docx)
                    #     if uploaded_file_extra and temp_path_extra:
                    #         uploaded_file_extra.save(temp_path_extra)
                    #
                    #     # ======================
                    #     print('temp_path_extra=====', temp_path_docx)
                    #     output_path = f"output_with_ocr_llm_run_all111111.docx"
                    #     doc_test = main(temp_path_docx, output_path)
                    #     print('==========', doc_test)
                    #     # ===========================
                    #
                    #     # ---- 解析投标文件 ----
                    #     # if filename_docx.lower().endswith(".docx"):
                    #     #     results_docx = read_docx(temp_path_docx)
                    #     # else:
                    #     #     results_docx = read_file(temp_path_docx)
                    #
                    #
                    #     # ---- 解析投标文件 ----
                    #     if filename_docx.lower().endswith(".docx"):
                    #         print(f"调用 read_docx，输入类型: {type(output_path)}")
                    #         results_docx = read_docx(output_path)
                    #     else:
                    #         print(f"调用 read_file，输入类型: {type(temp_path_docx)}")
                    #         results_docx = read_file(temp_path_docx)
                    #
                    #
                    #     # ---- 调用检查函数 ----
                    #     print('temp_path_extra+++++++++++++++', )
                    #     results = check_bid(results_docx, temp_path_extra, filename_extra if uploaded_file_extra else None)
                    #
                    #     app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")
                    #
                    # except Exception as e:
                    #     error = f"检查失败: {e}"
                    #     app.logger.error(f"检查文件失败: {e}")

                    try:
                        # 保存文件
                        print(f"temp_path_docx 是否存在: {os.path.exists(temp_path_docx)}")
                        uploaded_file_docx.save(temp_path_docx)
                        print(f"保存后 temp_path_docx 是否存在: {os.path.exists(temp_path_docx)}")
                        if uploaded_file_extra and temp_path_extra:
                            uploaded_file_extra.save(temp_path_extra)

                        print(f"temp_path_extra===== {temp_path_extra}")

                        # 获取分析类型
                        analysis_type = request.form.get("analysis_type", "shallow")  # 默认浅层分析

                        # 解析投标文件
                        if analysis_type == "deep":
                            # output_path = f"output_with_ocr_llm_run_all111111.docx"
                            # doc_test = main(temp_path_docx, output_path)
                            # print(f"========== doc_test 类型: {type(temp_path_docx)}, 值: {temp_path_docx}")
                            if filename_docx.lower().endswith(".docx"):
                                print(f"调用 read_docx，输入类型: {type(temp_path_docx)}")
                                results_docx = read_docx(temp_path_docx)
                                print(f"temp_path_extra！！！！！！！！！！！！！ {temp_path_docx}")
                                results = check_bid1(temp_path_docx, results_docx, temp_path_extra,
                                                    filename_extra if uploaded_file_extra else None)
                                app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")

                            else:
                                print(f"调用 read_file，输入类型: {type(temp_path_docx)}")
                                results_docx = read_file(temp_path_docx)
                                print(f"temp_path_extra+++++++++++++++ {temp_path_extra}")
                                results = check_bid(results_docx, temp_path_extra,
                                                    filename_extra if uploaded_file_extra else None)
                                app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")

                        else:  # shallow
                            if filename_docx.lower().endswith(".docx"):
                                print(f"调用 read_docx，输入类型: {type(temp_path_docx)}")
                                results_docx = read_docx(temp_path_docx)
                                print(f"temp_path_extra+++++++++++++++ {temp_path_extra}")
                                results = check_bid(results_docx, temp_path_extra,
                                                    filename_extra if uploaded_file_extra else None)
                                app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")

                            else:
                                print(f"调用 read_file，输入类型: {type(temp_path_docx)}")
                                results_docx = read_file(temp_path_docx)
                                print(f"temp_path_extra+++++++++++++++ {temp_path_extra}")
                                results = check_bid(results_docx, temp_path_extra,
                                                    filename_extra if uploaded_file_extra else None)
                                app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")

                        # print(f"temp_path_extra+++++++++++++++ {temp_path_extra}")
                        # results = check_bid(results_docx, temp_path_extra,
                        #                     filename_extra if uploaded_file_extra else None)
                        # app.logger.info(f"文件 {filename_docx}, {filename_extra or '未上传'} 检查完成")

                    except Exception as e:
                        error = f"检查失败: {e}"
                        app.logger.error(f"检查文件失败: {e}")





                    finally:
                        # ---- 清理临时文件 ----
                        for f in [temp_path_docx, temp_path_extra]:
                            if f and os.path.exists(f):
                                os.remove(f)

        return render_template("template.html", results=results, error=error, now=datetime.now())




def init_routes(app):
    @app.route("/", methods=["GET", "POST"])
    def index():
        results = []
        error = None
        print('**************')

        if request.method == "POST":
            uploaded_file_docx = request.files.get("file_docx")
            uploaded_file_extra = request.files.get("file_extra")  # 可选

            # ---- 必填文件检查 ----
            if not uploaded_file_docx or not uploaded_file_docx.filename.strip():
                error = "请上传投标文件（.docx 或 .pdf）"
            else:
                # 1. 获取原始文件名（用于日志、显示）
                original_filename_docx = uploaded_file_docx.filename.strip()
                original_filename_extra = uploaded_file_extra.filename.strip() if uploaded_file_extra and uploaded_file_extra.filename.strip() else None

                # 2. 生成安全存储文件名（防止路径注入）
                safe_filename_docx = secure_filename(original_filename_docx)
                safe_filename_extra = secure_filename(original_filename_extra) if original_filename_extra else None

                # 3. 自动补后缀（基于 mimetype）
                def add_extension_by_mimetype(file, filename):
                    if file.mimetype == "application/pdf":
                        return filename if filename.lower().endswith(".pdf") else filename + ".pdf"
                    elif file.mimetype == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                        return filename if filename.lower().endswith(".docx") else filename + ".docx"
                    elif file.mimetype == "application/msword":
                        return filename if filename.lower().endswith(".docx") else filename + ".docx"
                    return filename

                safe_filename_docx = add_extension_by_mimetype(uploaded_file_docx, safe_filename_docx)
                if uploaded_file_extra and safe_filename_extra:
                    safe_filename_extra = add_extension_by_mimetype(uploaded_file_extra, safe_filename_extra)

                # 4. 日志：显示原始文件名
                app.logger.info(
                    f"投标文件名: {original_filename_docx}, 补充文件名: {original_filename_extra or '未上传'}")

                # 5. 格式检查：检查补后缀后的安全文件名
                if not safe_filename_docx.lower().endswith((".docx", ".pdf")):
                    error = "投标文件必须是 .docx 或 .pdf 格式（无法识别类型）"
                    app.logger.warning(f"投标文件格式错误: {original_filename_docx} -> {safe_filename_docx}")
                elif uploaded_file_extra and safe_filename_extra and not safe_filename_extra.lower().endswith(
                        (".docx", ".pdf")):
                    error = "补充文件必须是 .docx 或 .pdf 格式"
                    app.logger.warning(f"补充文件格式错误: {original_filename_extra} -> {safe_filename_extra}")
                else:
                    # 6. 保存文件
                    temp_dir = "./temp_uploads"
                    os.makedirs(temp_dir, exist_ok=True)

                    temp_path_docx = os.path.join(temp_dir, f"temp_docx_{safe_filename_docx}")
                    temp_path_extra = os.path.join(temp_dir,
                                                   f"temp_extra_{safe_filename_extra}") if uploaded_file_extra and safe_filename_extra else None

                    print('temp_path_docx------', temp_path_docx)

                    try:
                        # 保存文件
                        uploaded_file_docx.save(temp_path_docx)
                        if uploaded_file_extra and temp_path_extra:
                            uploaded_file_extra.save(temp_path_extra)

                        print(f"保存成功: {temp_path_docx}")
                        if temp_path_extra:
                            print(f"保存成功: {temp_path_extra}")

                        # 获取分析类型
                        analysis_type = request.form.get("analysis_type", "shallow")

                        # 解析投标文件
                        if analysis_type == "deep":
                            if safe_filename_docx.lower().endswith(".docx"):
                                results_docx = read_docx(temp_path_docx)
                                results = check_bid1(temp_path_docx, results_docx, temp_path_extra,
                                                     original_filename_extra if uploaded_file_extra else None)
                            else:
                                results_docx = read_file(temp_path_docx)
                                results = check_bid(results_docx, temp_path_extra,
                                                    original_filename_extra if uploaded_file_extra else None)
                        else:  # shallow
                            if safe_filename_docx.lower().endswith(".docx"):
                                results_docx = read_docx(temp_path_docx)
                                results = check_bid(results_docx, temp_path_extra,
                                                    original_filename_extra if uploaded_file_extra else None)
                            else:
                                results_docx = read_file(temp_path_docx)
                                results = check_bid(results_docx, temp_path_extra,
                                                    original_filename_extra if uploaded_file_extra else None)

                        app.logger.info(



                            f"文件 {original_filename_docx}, {original_filename_extra or '未上传'} 检查完成")

                    except Exception as e:
                        error = f"文件处理失败: {str(e)}"
                        app.logger.error(f"检查文件失败: {e}", exc_info=True)

                    finally:
                        # 7. 清理临时文件
                        for path in [temp_path_docx, temp_path_extra]:
                            if path and os.path.exists(path):
                                try:
                                    os.remove(path)
                                    print(f"已删除临时文件: {path}")
                                except Exception as e:
                                    app.logger.warning(f"删除临时文件失败 {path}: {e}")



        return render_template("template.html", results=results, error=error, now=datetime.now())
