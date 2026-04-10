import os
import asyncio
import numpy as np
from flask import Flask, render_template, request, jsonify
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache, openai_embed
from lightrag.utils import EmbeddingFunc
import nest_asyncio

nest_asyncio.apply()

# === 配置 ===
DEFAULT_RAG_DIR = "index_default_0728_3"
WORKING_DIR = os.environ.get("RAG_DIR", DEFAULT_RAG_DIR)
LLM_MODEL = os.environ.get("LLM_MODEL", "deepseek-v3")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")
BASE_URL = os.environ.get("BASE_URL", "https://api.agicto.cn/v1")
API_KEY = os.environ.get("API_KEY", "YOUR_API_KEY")
EMBEDDING_MAX_TOKEN_SIZE = int(os.environ.get("EMBEDDING_MAX_TOKEN_SIZE", 8192))

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

# === 定义 LLM & Embedding ===
async def llm_model_func(prompt, system_prompt=None, history_messages=[], keyword_extraction=False, **kwargs) -> str:
    return await openai_complete_if_cache(
        model=LLM_MODEL,
        prompt=prompt,
        system_prompt=system_prompt or "你是建筑工程师，基于知识库精准回答。",
        history_messages=history_messages or [],
        base_url=BASE_URL,
        api_key=API_KEY,
        max_tokens=2048, #512
        temperature=0.7,
        **kwargs,
    )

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
    return embedding.shape[1]

# === 初始化 RAG ===
rag = LightRAG(
    working_dir=WORKING_DIR,
    llm_model_func=llm_model_func,
    embedding_func=EmbeddingFunc(
        embedding_dim=asyncio.run(get_embedding_dim()),
        max_token_size=EMBEDDING_MAX_TOKEN_SIZE,
        func=embedding_func,
    ),
    addon_params={"insert_batch_size": 20}
)

# === 启动 Flask ===
app = Flask(__name__, template_folder="templates")

# 主页路由 → 渲染 HTML
@app.route("/")
def index():
    return render_template("规范页面0805.html")

# 处理查询请求
@app.route("/query", methods=["POST"])
def query():
    data = request.get_json()
    user_query = data.get("query", "")
    if not user_query:
        return jsonify({"is_valid": False, "conclusion": "查询内容为空", "error_type": "EmptyInput"})

    try:
        response = rag.query(
            user_query,
            param=QueryParam(mode="mix", top_k=35)
        )
        print('++++', response)
        return jsonify({"is_valid": True, "conclusion": response})
    except Exception as e:
        return jsonify({"is_valid": False, "conclusion": str(e), "error_type": "ServerError"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


