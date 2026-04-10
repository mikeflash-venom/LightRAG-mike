# import sys
# import os
# # 添加 zhaobiao2 根目录到 sys.path
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
#
# from flask import Flask
# from werkzeug.exceptions import RequestEntityTooLarge
# from routes import init_routes
#
#
# app = Flask(__name__)
# # 最大上传文件大小 200MB
# app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024
#
# # 初始化路由
# init_routes(app)
#
# # 错误处理：文件过大
# @app.errorhandler(RequestEntityTooLarge)
# def handle_file_too_large(e):
#     from flask import render_template
#     return render_template('template.html', error="上传文件太大，超过 200MB 限制", results=None), 413
#
# if __name__ == "__main__":
#     app.run(debug=True)



import sys
import os
# 添加 zhaobiao2 根目录到 sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from flask import Flask
from werkzeug.exceptions import RequestEntityTooLarge
from routes import init_routes

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024

init_routes(app)

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    from flask import render_template
    return render_template('template.html', error="上传文件太大，超过 200MB 限制", results=None), 413

if __name__ == "__main__":
    app.run(debug=True)