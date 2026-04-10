from docx import Document
from openai import OpenAI

# ============ 配置 ============ #
client = OpenAI(
    api_key="YOUR_API_KEY",   # 换成你的 key
    base_url="https://api.agicto.cn/v1"
)

# 招标条款检查清单
BID_REQUIREMENTS = [
    {"条款号": "3.1.1（1）", "要求": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号": "3.1.1（2）", "要求": "设计费用清单必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（3）", "要求": "法定代表人身份证明书必须按招标文件规定格式完整提供，并要加盖投标人电子印章。"},
    {"条款号": "3.1.1（4）", "要求": "法定代表人授权委托书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号": "3.1.1（7）", "要求": "投标人概况必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（8）", "要求": "投标人近年财务状况表必须提供。"},
    {"条款号": "3.1.1（9）", "要求": "投标人类似业绩必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（10）", "要求": "投标人近年发生的诉讼及仲裁情况必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（11）", "要求": "项目负责人必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（13）", "要求": "其他人员汇总表必须按招标文件规定格式完整提供。"},
    {"条款号": "3.1.1（14）", "要求": "设计质量、进度、后期服务保证措施必须提供。"},
    {"条款号": "3.1.1（15）", "要求": "投标人必须按照招标文件第七章投标文件格式第15项其他相关资料中《投标人没有被限制或取消投标资格的承诺函》规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    {"条款号": "3.1.1（16）", "要求": "设计方案必须提供。"},
    {"条款号": "3.2.4", "要求": "投标报价不得高于最高投标限价3500000.00元。"},
    {"条款号": "3.4.2", "要求": "投标人缴纳的投标保证金满足招标文件规定。"},
    {"条款号": "-", "要求": "设计服务期限必须满足招标文件要求。"},
    {"条款号": "-", "要求": "投标人无违反《本招标项目禁止投标人串标、弄虚作假投标特别条款》的行为。"},
]

# ============ 读取 Word ============ #
def read_docx_fully(file_path):
    doc = Document(file_path)
    full_text = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            full_text.append(text)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text.strip()
                if text:
                    full_text.append(text)

    return "\n".join(full_text)

# ============ 调用大模型检查 ============ #
def check_with_llm(requirement_text, bid_text):
    prompt = f"""
你是一名资深招标文件审核专家。
请判断以下投标文件内容是否满足招标条款要求：
条款要求: {requirement_text}
投标文件内容: {bid_text}

请只输出：
✅ 符合要求
❌ 不符合要求，并简述理由
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一名资深招标文件审核专家"},
            {"role": "user", "content": prompt}
        ],
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

# ============ 主程序 ============ #
def check_bid_file(docx_path):
    bid_text = read_docx_fully(docx_path)
    report = []

    for req in BID_REQUIREMENTS:
        status = check_with_llm(req["要求"], bid_text)
        report.append({
            "条款号": req["条款号"],
            "要求": req["要求"],
            "状态": status
        })
    return report

if __name__ == "__main__":
    file_path = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy.docx"  # 这里换成你的投标文件路径
    results = check_bid_file(file_path)

    for item in results:
        print("条款:", item["条款号"])
        print("要求:", item["要求"])
        print("状态:", item["状态"])
        print("-" * 50)

