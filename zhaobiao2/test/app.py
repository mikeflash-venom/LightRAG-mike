from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import threading
from data_extraction import extract_notes_by_headings
from checking_logic import check_with_deepseek
from utils import log, status_log, result_output
import time
from knowledge_base import KnowledgeBase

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
    log(f"📖 提取知识库目录结构...")
    kb = KnowledgeBase()
    chapter_structure = kb.get_chapter_structure()
    log(f"✅ 提取目录结构: {chapter_structure}")
    print('chapter_structure+++++', chapter_structure)

    log(f"🚀 提取投标文件注意事项... 文件路径: {notes_path}")
    notes = extract_notes_by_headings(notes_path, chapter_structure)
    log(f"✅ 提取 {len(notes)} 条注意事项: {list(notes.keys())}")
    if not notes:
        log("⚠️ 警告：未提取到任何注意事项，请检查文件格式或内容。")

    log("🤖 正在检查中...")
    start = time.time()
    result = check_with_deepseek(notes)
    duration = time.time() - start
    log(f"✅ 检查完成，耗时 {duration:.2f} 秒")

    for sec_title, sec in result.items():
        for item in sec['missed']:
            result_output.append(f"❌【{sec_title}】不符合 - {item['note_title']}：{item['explanation']}")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)