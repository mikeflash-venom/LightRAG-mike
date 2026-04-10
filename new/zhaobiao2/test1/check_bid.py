from docx import Document
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils import log, result_output
from openai import OpenAI

# 初始化大模型客户端
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)

# 招标文件标准
BID_STANDARDS = [
    {"条款": "3.1.1（1）", "内容": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款": "3.1.1（2）", "内容": "设计费用清单必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（3）", "内容": "法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
    {"条款": "3.1.1（4）",
     "内容": "法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款": "3.1.1（7）", "内容": "投标人概况必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（8）", "内容": "投标人近年财务状况表必须提供。"},
    {"条款": "3.1.1（9）", "内容": "投标人类似业绩必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（10）", "内容": "投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（11）", "内容": "项目负责人必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（13）", "内容": "其他人员汇总表必须按招标文件规定格式完整提供。"},
    {"条款": "3.1.1（14）", "内容": "设计质量、进度、后期服务保证措施必须提供。"},
    {"条款": "3.1.1（15）",
     "内容": "投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款": "3.1.1（16）", "内容": "设计方案必须提供。"},
    {"条款": "3.2.4", "内容": "投标报价不得高于最高投标限价3500000.00元。"},
    {"条款": "3.4.2", "内容": "投标人缴纳的投标保证金满足招标文件规定。"},
    {"条款": "-", "内容": "设计服务期限必须满足招标文件要求。"},
    {"条款": "-", "内容": "投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。"}
]

# Word 文档按章节提取
CHAPTER_TITLES = [
    "1、投标承诺书", "2、设计费用清单", "3、法定代表人身份证明书", "4、法定代表人授权委托书",
    "5、联合体协议书", "6、联合体主办方证明书", "7、投标人概况", "8、投标人近年财务状况表",
    "9、投标人类似业绩表", "10、投标人近年发生的诉讼及仲裁情况", "11、项目负责人",
    "12、主要专业设计负责人", "13、其他人员汇总表", "14、设计质量、进度、后期服务保证措施",
    "15、其他相关资料"
]


def read_docx(file_path):
    doc = Document(file_path)
    return [p.text.strip() for p in doc.paragraphs if p.text.strip()]


def split_by_chapter(paragraphs):
    chapters = {}
    current_title = None
    current_lines = []
    for para in paragraphs:
        if any(para.startswith(title.split('、')[0]) for title in CHAPTER_TITLES):
            if current_title:
                chapters[current_title] = "\n".join(current_lines)
            current_title = para
            current_lines = [para]
        else:
            current_lines.append(para)
    if current_title:
        chapters[current_title] = "\n".join(current_lines)
    return chapters


def check_clause_with_model(clause_content, chapter_text):
    prompt = f"""
你是招标文件审核专家。
请根据以下招标标准检查投标文件章节内容是否符合。

招标要求: {clause_content}
投标文件章节内容: {chapter_text}

请输出：
1. 首行：【条款号】 + ✅ 或 ❌ + 简短说明
2. 后续可列出发现的问题
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是资深招标文件审核员。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            timeout=30
        )
        result_text = response.choices[0].message.content.strip()
        if "✅" in result_text:
            status = "符合"
        else:
            status = "不符合"
        return {"条款": clause_content, "状态": status, "说明": result_text}
    except Exception as e:
        return {"条款": clause_content, "状态": "检查失败", "说明": str(e)}


def check_bid_file(file_path):
    paragraphs = read_docx(file_path)
    chapters = split_by_chapter(paragraphs)
    log(f"提取到 {len(chapters)} 个章节")

    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_clause = {}
        for clause in BID_STANDARDS:
            clause_text = clause["内容"]
            # 对应章节（简单匹配章节包含关键字）
            chapter_text = next((chap for title, chap in chapters.items() if clause_text.split()[0] in title),
                                "\n".join(paragraphs))
            future = executor.submit(check_clause_with_model, clause_text, chapter_text)
            future_to_clause[future] = clause_text

        for future in as_completed(future_to_clause):
            res = future.result()
            result_output.append(res)
            log(f"条款检查完成: {res['条款']} 状态: {res['状态']}")

