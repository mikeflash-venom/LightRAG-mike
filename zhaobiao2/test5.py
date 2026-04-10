from docx import Document
import re
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# 配置 DeepSeek API
client = OpenAI(
    api_key="YOUR_API_KEY",  # 请替换为你自己的 API Key
    base_url="https://api.agicto.cn/v1"
)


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
# 打印检查结果报告
# -----------------------------
def print_report(sections, result):
    for section_title, section_report in result.items():
        print(f"\n📘 章节: {section_title}（内容预览：{sections[section_title][:50]}...）")

        print(f"  ✅ 符合项（{len(section_report['matched'])} 条）:")
        for item in section_report['matched']:
            print(f"    - {item['note_title']}：{item['note_text'][:40]}...")
            print(f"      ✅ 理由：{item['explanation'][:100]}...\n")

        print(f"  ❌ 不符合项（{len(section_report['missed'])} 条）:")
        for item in section_report['missed']:
            print(f"    - {item['note_title']}：{item['note_text'][:40]}...")
            print(f"      ⚠️ 问题分析：{item['explanation'][:200]}...\n")


# -----------------------------
# 主程序入口
# -----------------------------
def main():
    notes_docx_path = "F:\\Ubuntu\\招标\\文字提取和分析2_test_cut.docx"
    chapters_docx_path = "F:\\Ubuntu\\招标\\第一章 招标公告.docx"

    print("\n🚀 开始提取注意事项...")
    notes_by_section = extract_docx_notes(notes_docx_path)

    print("\n📖 开始提取正文章节...")
    sections = extract_docx_content_by_sections(chapters_docx_path)

    print("\n🤖 正在检查每章是否满足注意事项...")
    start_time = time.time()
    result = check_with_deepseek_parallel(sections, notes_by_section, max_workers=6)
    end_time = time.time()

    print("\n✅ 检查完成，用时 {:.2f} 秒".format(end_time - start_time))
    print_report(sections, result)






if __name__ == "__main__":
    main()

