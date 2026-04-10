import os
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache, openai_embed
from lightrag.utils import EmbeddingFunc
import numpy as np
import asyncio
import nest_asyncio
import textract
import argparse

# Apply nest_asyncio to solve event loop issues
nest_asyncio.apply()

# Configure working directory
DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_chunks"
# DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_test"

WORKING_DIR = os.environ.get("RAG_DIR", f"{DEFAULT_RAG_DIR}")
print(f"WORKING_DIR: {WORKING_DIR}")
LLM_MODEL = os.environ.get("LLM_MODEL", "deepseek-v3")
print(f"LLM_MODEL: {LLM_MODEL}")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")
print(f"EMBEDDING_MODEL: {EMBEDDING_MODEL}")
EMBEDDING_MAX_TOKEN_SIZE = int(os.environ.get("EMBEDDING_MAX_TOKEN_SIZE", 8192))
print(f"EMBEDDING_MAX_TOKEN_SIZE: {EMBEDDING_MAX_TOKEN_SIZE}")
BASE_URL = os.environ.get("BASE_URL", "https://api.agicto.cn/v1")
print(f"BASE_URL: {BASE_URL}")
API_KEY = os.environ.get("API_KEY", "YOUR_API_KEY")
print(f"API_KEY: {API_KEY}")

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

# LLM model function
async def llm_model_func(
    prompt, system_prompt=None, history_messages=[], keyword_extraction=False, **kwargs
) -> str:
    # Enhanced prompt for complete table
#     enhanced_prompt = f"""
#     {prompt}
# 请将所有条款输出为 JSON 数组，每个元素包含：
# - 条款号
# - 要求
# 如果条款中包含金额限制（如“最高投标限价”），请增加字段 "数值限制"，只填写数字，不要写单位、不写文字。
# 确保数字完全保留原始数值，不要改写（例如 "3,000,000" 或 "3000000" 都可以，但不要写成 "300万"）。
# 示例：
# [
#   {{"条款号": "3.1.1（1）", "要求": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"}},
#   {{"条款号": "3.2.4", "要求": "投标报价不得高于最高投标限价3000000元。", "数值限制": 3000000}}
# ]
# """

    enhanced_prompt = f"""
    {prompt}
    商务标详细评审标准内容中评分项目有哪些？
    """

    # enhanced_prompt = """
    # 请从《评标办法》中提取两部分内容，并返回一个 JSON：
    #
    # {
    #   "初步评审标准": [
    #     {
    #       "条款号": "...",
    #       "要求": "...",
    #       "数值限制": "..."  // 如果有最高投标限价，请写在这里，只填写数字，不要写单位、不写文字
    #     }
    #   ],
    #   "评分项目": [
    #     "评分项1",
    #     "评分项2"
    #   ]
    # }
    #
    # 请严格按照以下要求：
    # 1. 输出必须是 JSON 数组，格式完全符合 JSON 语法。
    # 2. 每个元素包含：
    #    - "条款号"
    #    - "要求"
    #    - 如果条款中包含金额限制（如“最高投标限价”），请增加字段 "数值限制"，只填写数字，不要写单位、不写文字。
    # 3. 确保数字完全保留原始数值，不要改写（例如 "3,000,000" 或 "3000000" 都可以，但不要写成 "300万"）。
    # 4. 条款内容必须逐字保留招标文件原文，不要省略或改写。
    # 5. "评分项目" 只输出评分项名称，不要附带描述。
    #
    # 示例：
    # [
    #   {"条款号": "3.1.1（1）", "要求": "投标承诺书必须按招标文件规定格式完整提供，并要加盖投标人电子印章、法定代表人电子印章。"},
    #   {"条款号": "3.2.4", "要求": "投标报价不得高于最高投标限价3000000元。", "数值限制": 3000000}
    # ]
    # """

    response = await openai_complete_if_cache(
        model=LLM_MODEL,
        prompt=enhanced_prompt,
        system_prompt=system_prompt or "你是建筑工程师，基于知识库精准回答，确保包含所有页面表格内容。",
        history_messages=history_messages or [],
        base_url=BASE_URL,
        api_key=API_KEY,
        max_tokens=4000,
        temperature=0.7,
        **kwargs,
    )
    print("raw_llm_response===========", response)
    print("llm_input_context===========", prompt)  # Debug LLM input
    return response

# Embedding function
async def embedding_func(texts: list[str]) -> np.ndarray:
    return await openai_embed(
        texts=texts,
        model=EMBEDDING_MODEL,
        base_url=BASE_URL,
        api_key=API_KEY,
    )

async def get_embedding_dim():
    test_text = ["This is a test sentence."]
    embedding = await embedding_func(test_text)
    embedding_dim = embedding.shape[1]
    print(f"{embedding_dim=}")
    return embedding_dim

# Initialize RAG instance
rag = LightRAG(
    working_dir=WORKING_DIR,
    llm_model_func=llm_model_func,
    embedding_func=EmbeddingFunc(
        embedding_dim=asyncio.run(get_embedding_dim()),
        max_token_size=EMBEDDING_MAX_TOKEN_SIZE,
        func=embedding_func,
    ),
    addon_params={
        "insert_batch_size": 20
    }
)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run LightRAG query")
    parser.add_argument("--query", type=str, help="Query string")
    parser.add_argument("--get-structure", action="store_true", help="Get chapter structure")
    args = parser.parse_args()
    print('args.query---------', args.query)

    # Increase top_k to retrieve more chunks
    # result = rag.query(args.query, param=QueryParam(mode="mix", top_k=200, with_sources=True))
    response = rag.query(args.query, param=QueryParam(mode="mix", top_k=200))
    print("result=======",response)
    print("通用规范查询结果：{response}".format(response=response))

    # results = rag.search(args.query, top_k=50)
    # for i, r in enumerate(results):
    #     print(f"--- Chunk {i} ---")
    #     print(r["text"])
