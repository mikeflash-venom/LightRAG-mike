from openai import OpenAI
import json
import re


# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.wlai.vip/v1"
)


def semantic_match(requirement: str, sections: dict):
    """
    用大模型找满足条款要求的相关章节。
    直接让 LLM 判断哪些章节相关，不限制数量。
    返回列表：章节标题
    """
    section_list = "\n".join([f"{i+1}. {t} -> {c[:60]}..." for i, (t, c) in enumerate(sections.items())])

    messages = [
        {"role": "system", "content": "你是一个文档分析助手。"},
        {"role": "user", "content": f"""
条款要求:
{requirement}

候选章节如下（标题 -> 内容摘要）:
{section_list}

请严格遵守：
1. 分析哪些章节内容与条款要求的核心内容直接相关，仅返回最匹配的章节标题。
2. 核心内容是指条款中明确提到的文档或要求（例如“投标承诺书”），忽略间接相关的章节（如涉及“法定代表人”但非核心要求的章节）。
3. 只返回一个或少数最相关的章节标题，必须是 JSON 数组格式。
4. 不要输出解释说明或多余内容。
"""}
    ]

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0
    )

    raw_output = resp.choices[0].message.content.strip()

    # 去掉 ```json 包裹
    raw_output = re.sub(r"^```[a-zA-Z]*\n?", "", raw_output)
    raw_output = re.sub(r"\n?```$", "", raw_output)

    try:
        result = json.loads(raw_output)
        if isinstance(result, list):
            return [str(r) for r in result]
        else:
            return [str(result)]
    except Exception as e:
        print("⚠️ JSON解析失败:", e)
        return [raw_output]

