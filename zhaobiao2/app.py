from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import threading

from test5 import extract_docx_notes, extract_docx_content_by_sections, check_with_deepseek_parallel, print_report
from multiprocessing import Process, Queue
import subprocess
import sys
import time
from docx import Document
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from openai import OpenAI


app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])




# 配置 DeepSeek API
client = OpenAI(
    api_key="YOUR_API_KEY",  # 请替换为你自己的 API Key
    base_url="https://api.agicto.cn/v1"
)


# 全局变量用于记录检查进度
status_log = []
result_output = []


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_files():
    global status_log, result_output
    status_log.clear()
    result_output.clear()


    notes_file = request.files['notes']
    chapter_file = request.files['chapter']

    notes_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(notes_file.filename))
    chapter_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(chapter_file.filename))

    notes_file.save(notes_path)
    chapter_file.save(chapter_path)

    thread = threading.Thread(target=run_check, args=(notes_path, chapter_path))
    thread.start()

    return jsonify({"status": "running"})


@app.route('/status')
def get_status():
    return jsonify({"logs": status_log, "results": result_output})


def log(msg):
    status_log.append(msg)
    print(msg)

def extract_docx_notes(docx_path):
    doc = Document(docx_path)
    notes_by_section = {}
    current_title = None
    current_lines = []

    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if not text:
            continue

        # 如果是新段落（如 “一、” “二、”）
        if re.match(r"^[一二三四五六七八九十]+、$", text):
            # 如果之前有内容，保存
            if current_title and current_lines:
                notes_by_section[current_title] = "\n".join(current_lines)
            # 开始新的段落
            current_title = f"段落{len(notes_by_section)+1}"
            current_lines = [text]
        else:
            current_lines.append(text)

    # 最后一段也要保存
    if current_title and current_lines:
        notes_by_section[current_title] = "\n".join(current_lines)

    print(f"✅ 提取到 {len(notes_by_section)} 个注意事项段落")
    return notes_by_section


def extract_docx_content_by_sections(docx_path):
    doc = Document(docx_path)
    sections = {}
    current_section = None
    current_text = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        # 正确提取形如“第一章 招标公告”的标题作为新章节
        section_match = re.match(r"^第[一二三四五六七八九十]+章\s?.*", text)
        if section_match:
            if current_section:
                sections[current_section] = "\n".join(current_text)
            current_section = text
            current_text = [text]
        else:
            current_text.append(text)

    if current_section:
        sections[current_section] = "\n".join(current_text)

    print(f"✅ 提取到 {len(sections)} 个正文章节")
    return sections


# -----------------------------
# 并发执行多章节与多注意事项匹配检查
# -----------------------------
def check_with_deepseek_parallel(sections, notes_by_section, max_workers=5):
    report = {content_key: {"matched": [], "missed": []} for content_key in sections}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_context = {}

        for content_key, content_text in sections.items():
            for note_index, (note_key, note_text) in enumerate(notes_by_section.items()):
                future = executor.submit(
                    check_single_note,
                    note_text,
                    content_text,
                    note_index,
                    len(notes_by_section)
                )
                future_to_context[future] = (content_key, note_key)

        for future in as_completed(future_to_context):
            section_title, note_title = future_to_context[future]
            result_type, note_text, explanation = future.result()
            report[section_title][result_type].append({
                "note_title": note_title,
                "note_text": note_text,
                "explanation": explanation
            })

    return report


# -----------------------------
# 单条注意事项对单章正文进行检查
# -----------------------------
def check_single_note(note_section, content_section, note_index, total_notes):
    prompt = (
        f"你是一名资深的招标文件审核专家，请判断以下正文内容是否符合指定的注意事项要求。\n\n"
        f"📝 注意事项:\n{note_section}\n\n"
        f"📄 正文内容:\n{content_section}\n\n"
        f"请回答：该正文是否完全符合注意事项？如果不符合，请详细指出不符合的地方。\n"
        f"最后总结为：符合 / 不符合。"
    )

    try:
        print(f"🔍 正在检查第 {note_index + 1}/{total_notes} 个注意事项...")
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名招标文件审核员，逐条检查是否符合注意事项。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            timeout=30
        )
        result = response.choices[0].message.content.strip()
        is_match = "符合" in result and "不符合" not in result
        return ("matched" if is_match else "missed", note_section, result)
    except Exception as e:
        return ("missed", note_section, f"[请求失败] {e}")



def run_check(notes_path, chapter_path):
    import time

    log("🚀 提取注意事项...")
    notes = extract_docx_notes(notes_path)
    log(f"✅ 提取 {len(notes)} 条注意事项。")

    log("📖 提取正文章节...")
    chapters = extract_docx_content_by_sections(chapter_path)
    log(f"✅ 提取 {len(chapters)} 个章节。")

    log("🤖 正在检查中...")
    start = time.time()
    result = check_with_deepseek_parallel(chapters, notes, max_workers=4)
    duration = time.time() - start
    log(f"✅ 检查完成，耗时 {duration:.2f} 秒")

    # 整理结果
    for sec_title, sec in result.items():
        for item in sec['missed']:
            result_output.append(f"❌【{sec_title}】不符合 - {item['note_title']}：{item['explanation']}")


def run_script(script_path: str, query: str, queue: Queue):
    try:
        command = [sys.executable, script_path, "--query", query]
        print(f"Running script: {' '.join(command)}")
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        print('result========', result)
        output = result.stdout.strip()
        queue.put({"result": output})
    except subprocess.CalledProcessError as e:
        queue.put({"error": f"脚本 {script_path} 执行失败: {e.stderr}"})
    except Exception as e:
        queue.put({"error": f"未知错误: {e}"})



def main():
    CATEGORY_MAP = '.\examples\lightrag_api_zhaobiao.py'
    category_script = CATEGORY_MAP
    print('category_script------', category_script)
    query = "法定代表人身份证明书内容是什么？输出表格"
    category_queue = Queue()
    category_process = Process(target=run_script, args=(category_script, query, category_queue))
    start_time = time.time()
    category_process.start()
    category_process.join()
    execution_time = time.time() - start_time
    category_result = category_queue.get()
    print('category_result=======', category_result)
    print(f'执行耗时: {execution_time:.2f} 秒')  # 添加耗时显示
    if not category_result:
        print("⚠️ 结果为空，请检查脚本或知识库！")



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)

