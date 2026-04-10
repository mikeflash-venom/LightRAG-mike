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

# DEFAULT_RAG_DIR = "index_default1"
# DEFAULT_RAG_DIR = "index_default_zhaobiao0627_1"
# DEFAULT_RAG_DIR = "index_default_zhaobiao_shangwubiao"
# DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_shangwubiao"
# DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_all"
# DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_chunks"
DEFAULT_RAG_DIR = "F:\\Ubuntu\\Graphrag0.3.0\\LightRAG-main\\index_default_zhaobiao_zigeshengcha"

# Configure working directory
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
    return await openai_complete_if_cache(
        model=LLM_MODEL,
        prompt=prompt,
        system_prompt=system_prompt or "你是建筑工程师，基于知识库精准回答。",
        history_messages=history_messages or [],
        base_url=BASE_URL,
        api_key=API_KEY,
        max_tokens=512,
        temperature=0.7,
        **kwargs,
    )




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
        "insert_batch_size": 20  # Process 20 documents per batch
    }
)


# --------------------------------------------------------
# 定义文件夹路径
# folder_path = "F:\\Ubuntu\\招标\\zhao\\zhaobiao\\商务标"
# folder_path = "F:\\Ubuntu\\招标\zhao\\zhaobiao_all"
# folder_path = "F:\\Ubuntu\\招标\zhao\\zhaobiao_test"
folder_path = "F:\\Ubuntu\\招标\\zhao\\new_project\\916-1\\zhaobiao_knowlegde"
# 获取文件夹中的所有文件名
file_names = os.listdir(folder_path)
import re
# 过滤出 PDF 文件
pdf_files = [f for f in file_names if f.endswith('.pdf')]  # 仅处理 PDF 文件
print('pdf_files******', pdf_files)

# 批量处理 PDF 文件
for file_name in pdf_files:
   file_path = os.path.join(folder_path, file_name)
   print('file_path========', file_path)
   # 提取 PDF 文件的文本内容
   try:
       text_content = textract.process(file_path)  # 使用 textract 提取文本
       print(f"Text extracted from {file_name}:")
       print(text_content.decode('utf-8'))  # 打印提取的文本
       # ========================================================
       text = text_content.decode("utf-8")
       chunks = re.split(r"(?=\d+\.\d+\.\d+)", text)  # 按条款号切
       rag.insert(chunks)
       # ========================================================
       # 将提取的文本插入到 rag 中
       # rag.insert([text_content.decode('utf-8')])  # 传递一个列表给 rag.insert()

   except Exception as e:
       print(f"Error processing {file_name}: {e}")

#--------------------------------------------------------


# query = "二级到四级手术室送风速度和换气次数的检验应符合哪些要求，包括公式"
# query = "医疗卫生建筑可分为几类？"
# query = "绿色建筑设计可分为以下几个阶段？"
# query = "人睡眠时的安静程度，理想状态是A声级多少以下？"
# response = rag.query(
#     query,
#     param=QueryParam(
#         mode="mix",  # 混合模式：向量+图谱检索
#         top_k=35,  # 返回Top-5相关结果
#     )
# )
# print(f"查询结果：{response}")


query = "《投标文件初步评审标准》有哪些内容？把所有细节找出来，包括数据"
response = rag.query(
    query,
    param=QueryParam(
        mode="mix",  # 混合模式：向量+图谱检索
        top_k=35,  # 返回Top-5相关结果
    )
)
print(f"查询结果：{response}")


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Run LightRAG query")
#     parser.add_argument("--query", type=str, help="Query string")
#     args = parser.parse_args()
#     print('args.query---------', args.query)
#     response = rag.query(args.query, param=QueryParam(mode="mix", top_k=35))
#     print(f"通用规范查询结果：{response}")
#


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Run LightRAG query")
#     parser.add_argument("--query", type=str, help="Query string")
#     parser.add_argument("--get-structure", action="store_true", help="Get chapter structure")
#     args = parser.parse_args()
#     print('args.query---------', args.query)
#
#     if args.get_structure:
#         # 假设知识库中已索引的结构，返回小标题列表
#         structure = ["1、投标承诺书", "2、设计费用清单", "3、法定代表人身份证明书",
#                      "4、法定代表人授权委托书", "5、联合体协议书"]
#         print("\n".join(structure))
#         import sys
#         sys.exit(0)
#     elif args.query:
#         response = rag.query(args.query, param=QueryParam(mode="mix", top_k=35))
#         print(f"通用规范查询结果：{response}")



# query = "知识库内容是什么？"  # 2000人
# response = rag.query(
#     query,
#     param=QueryParam(
#         mode="mix",  # 混合模式：向量+图谱检索
#         top_k=16,  # 返回Top-5相关结果
#     )
# )
# print(f"查询结果：{response}")




