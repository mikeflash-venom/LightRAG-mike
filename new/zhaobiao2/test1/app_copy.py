# check_bid_by_chapter.py

from docx import Document
import re
from openai import OpenAI

# -------------------- 配置大语言模型 --------------------
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"  # 或者你的OpenAI endpoint
)

# -------------------- 招标条款 --------------------
BID_REQUIREMENTS = [
    {"条款号":"3.1.1（1）", "要求":"投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。", "章节":"1、投标承诺书"},
    {"条款号":"3.1.1（2）", "要求":"设计费用清单必须按招标文件规定格式完整提供。", "章节":"2、设计费用清单"},
    {"条款号":"3.1.1（3）", "要求":"法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。", "章节":"3、法定代表人身份证明书"},
    {"条款号":"3.1.1（4）", "要求":"法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。", "章节":"4、法定代表人授权委托书"},
    {"条款号":"3.1.1（7）", "要求":"投标人概况必须按招标文件规定格式完整提供。", "章节":"7、投标人概况"},
    {"条款号":"3.1.1（8）", "要求":"投标人近年财务状况表必须提供。", "章节":"8、投标人近年财务状况表"},
    {"条款号":"3.1.1（9）", "要求":"投标人类似业绩必须按招标文件规定格式完整提供。", "章节":"9、投标人类似业绩表"},
    {"条款号":"3.1.1（10）", "要求":"投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。", "章节":"10、投标人近年发生的诉讼及仲裁情况"},
    {"条款号":"3.1.1（11）", "要求":"项目负责人必须按招标文件规定格式完整提供。", "章节":"11、项目负责人"},
    {"条款号":"3.1.1（13）", "要求":"其他人员汇总表必须按招标文件规定格式完整提供。", "章节":"13、其他人员汇总表"},
    {"条款号":"3.1.1（14）", "要求":"设计质量、进度、后期服务保证措施必须提供。", "章节":"14、设计质量、进度、后期服务保证措施"},
    {"条款号":"3.1.1（15）", "要求":"投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。", "章节":"15、其他相关资料"},
    {"条款号":"3.1.1（16）", "要求":"设计方案必须提供。", "章节":"16、设计方案"},
    {"条款号":"3.2.4", "要求":"投标报价不得高于最高投标限价3500000.00元。", "章节":"2、设计费用清单", "数值限制":3500000.00},
    {"条款号":"3.4.2", "要求":"投标人缴纳的投标保证金满足招标文件规定。", "章节":"-"},
    {"条款号":"-", "要求":"设计服务期限必须满足招标文件要求。", "章节":"-"},
    {"条款号":"-", "要求":"投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。", "章节":"-"}
]

# -------------------- 工具函数 --------------------
def read_docx(file_path):
    """读取Word文件，返回段落列表"""
    doc = Document(file_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return paragraphs

def split_by_chapter(paragraphs):
    """
    按章节标题拆分文档，返回 {章节标题: 内容} 字典
    假设章节标题类似: '1、投标承诺书'
    """
    chapters = {}
    current_chapter = "未分类"
    content = []

    chapter_pattern = re.compile(r"^\d+、.*")  # 匹配 '1、投标承诺书' 形式
    for para in paragraphs:
        if chapter_pattern.match(para):
            if content:
                chapters[current_chapter] = "\n".join(content)
            current_chapter = para
            content = []
        else:
            content.append(para)
    if content:
        chapters[current_chapter] = "\n".join(content)
    return chapters

def extract_bid_amount(text):
    """从文本中提取投标总报价"""
    pattern = r"(?:总报价|投标报价)\D*([\d,]+\.?\d*)"
    match = re.search(pattern, text)
    if match:
        return float(match.group(1).replace(",", ""))
    return None

def check_with_llm(requirement_text, bid_text):
    """使用大语言模型检查投标文件条款"""
    prompt = f"""
你是一名资深招标文件审核专家。
请判断以下投标文件内容是否满足招标条款要求：
条款要求: {requirement_text}
投标文件内容: {bid_text}

请输出格式:
✅ 符合要求
❌ 不符合要求，并简述理由
只输出结果，不要其他解释。
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名资深招标文件审核员"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            timeout=30
        )
        result_text = response.choices[0].message.content.strip()
        return result_text
    except Exception as e:
        return f"❌ 检查失败: {e}"

# -------------------- 主检查函数 --------------------
def check_bid_file(docx_path):
    paragraphs = read_docx(docx_path)
    chapters = split_by_chapter(paragraphs)
    full_text = "\n".join(paragraphs)
    report = []

    for req in BID_REQUIREMENTS:
        条款号 = req.get("条款号", "-")
        要求 = req.get("要求", "")
        数值限制 = req.get("数值限制", None)
        章节 = req.get("章节", "-")

        # 取对应章节文本，如果章节为"-"则使用全文
        chapter_text = chapters.get(章节, full_text)

        # 数值条款直接比较
        if 数值限制 is not None:
            bid_amount = extract_bid_amount(chapter_text)
            if bid_amount is None:
                status = "❌ 未找到投标总报价"
            elif bid_amount > 数值限制:
                status = f"❌ 投标报价 {bid_amount} 超过最高限价 {数值限制}"
            else:
                status = f"✅ 投标报价 {bid_amount} 符合要求"
        else:
            # 其他条款调用大语言模型
            status = check_with_llm(要求, chapter_text)

        report.append({
            "条款号": 条款号,
            "要求": 要求,
            "状态": status,
            "文件片段": chapter_text[:200]  # 输出对应章节前200字符
        })

    return report

# -------------------- 运行示例 --------------------
if __name__ == "__main__":
    file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"
    results = check_bid_file(file_path)
    for item in results:
        print("条款:", item["条款号"])
        print("要求:", item["要求"])
        print("状态:", item["状态"])
        print("文件片段:", item["文件片段"])
        print("-"*50)


