# import sys
# import os
# # 添加 zhaobiao2 根目录到 sys.path
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
#
# from flask import Flask
# from werkzeug.exceptions import RequestEntityTooLarge
# from routes import init_routes
#
# app = Flask(__name__)
# app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024
#
# init_routes(app)
#
# @app.errorhandler(RequestEntityTooLarge)
# def handle_file_too_large(e):
#     from flask import render_template
#     return render_template('F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\zhaobiao2\\final_project2\\templates\\template.html', error="上传文件太大，超过 200MB 限制", results=None), 413
#
# if __name__ == "__main__":
#     app.run(debug=True)



# import sys
# import os
# from flask import Flask, render_template
# from werkzeug.exceptions import RequestEntityTooLarge
# from routes import init_routes
#
# # 添加 zhaobiao2 根目录到 sys.path
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
#
# # 指定模板路径
# template_dir = r"F:\Ubuntu\Graphrag0.3.0\LightRAG-main\zhaobiao2\final_project2\templates"
# app = Flask(__name__, template_folder=template_dir)
#
# app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
#
# # 初始化路由
# init_routes(app)
#
# # 文件过大错误处理
# @app.errorhandler(RequestEntityTooLarge)
# def handle_file_too_large(e):
#     return render_template(
#         "template.html",
#         error="上传文件太大，超过 500MB 限制",
#         results=None
#     ), 413
#
# if __name__ == "__main__":
#     # app.run(debug=True)
#     app.run(host="0.0.0.0", port=5030, debug=True)



import socket
from flask import Flask, render_template
from werkzeug.exceptions import RequestEntityTooLarge
from routes import init_routes, init_debug_routes

# Flask 初始化
app = Flask(__name__, template_folder=r"F:\Ubuntu\Graphrag0.3.0\LightRAG-main\zhaobiao2\final_project2\templates")
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024

# 初始化路由
init_routes(app)

# Debug 调试应用（第二个端口）
debug_app = Flask(__name__, template_folder=r"F:\Ubuntu\Graphrag0.3.0\LightRAG-main\zhaobiao2\final_project2\templates")
init_debug_routes(debug_app)

# 文件过大错误处理
@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    return render_template(
        "template.html",
        error="上传文件太大，超过 500MB 限制",
        results=None
    ), 413

def get_local_ip():
    """
    获取本机局域网 IP 地址
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 不需要真的连接，给任意 IP 用于获取本机网卡 IP
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

# if __name__ == "__main__":
#     port = 5030
#     local_ip = get_local_ip()
#     print(f"Flask 已启动！")
#     print(f"- 本机访问: http://localhost:{port}/")
#     print(f"- 局域网访问: http://{local_ip}:{port}/")
#     print("\n⚠️ 请确保防火墙已开放此端口，并且电脑连接在局域网中\n")
#     app.run(host="0.0.0.0", port=port, debug=True)

if __name__ == "__main__":
    import threading

    main_port = 5030
    debug_port = 5031
    local_ip = get_local_ip()

    print("Flask 已启动！")
    print(f"- 本机访问: http://localhost:{main_port}/")
    print(f"- 局域网访问: http://{local_ip}:{main_port}/")
    print(f"- Prompt 调试页(本机): http://localhost:{debug_port}/debug-prompt")
    print(f"- Prompt 调试页(局域网): http://{local_ip}:{debug_port}/debug-prompt")
    print("\n请确保防火墙放行 5030/5031 端口，并在同一网络内访问\n")

    def run_main():
        app.run(host="0.0.0.0", port=main_port, debug=False, use_reloader=False)

    def run_debug():
        debug_app.run(host="0.0.0.0", port=debug_port, debug=False, use_reloader=False)

    t1 = threading.Thread(target=run_main, daemon=True)
    t2 = threading.Thread(target=run_debug, daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
