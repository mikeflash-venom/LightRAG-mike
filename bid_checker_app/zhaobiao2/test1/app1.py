from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import threading
import time
from check_bid import check_bid_file
from utils import log, status_log, result_output

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    global status_log, result_output
    status_log.clear()
    result_output.clear()

    notes_file = request.files['notes']
    if notes_file.filename == '':
        return jsonify({"status": "error", "message": "未选择文件"})
    notes_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(notes_file.filename))
    notes_file.save(notes_path)
    log(f"✅ 文件保存成功: {notes_path}")

    thread = threading.Thread(target=run_check, args=(notes_path,))
    thread.start()

    return jsonify({"status": "running"})

@app.route('/status')
def get_status():
    return jsonify({"logs": status_log, "results": result_output})

def run_check(notes_path):
    log(f"📖 开始检查投标文件...")
    start_time = time.time()
    check_bid_file(notes_path)
    duration = time.time() - start_time
    log(f"✅ 检查完成，耗时 {duration:.2f} 秒")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
