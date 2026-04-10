from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import shutil
import os

# 这里导入你写的算法函数
from app_copy2_4 import check_bid

app = FastAPI()

# 允许跨域访问（前后端分离时也能调接口）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载 static 文件夹
# 目录结构示例:
# bid_checker_app/
# ├── app.py
# ├── index.html
# └── static/
#       ├── style.css
#       └── script.js
app.mount("/static", StaticFiles(directory="static"), name="static")

# 首页路由 -> 返回 index.html
@app.get("/")
async def get_index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "index.html"))

# 上传接口 -> 调用 check_bid 分析文档
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    # 把上传的文件临时保存
    tmp_path = tempfile.mktemp(suffix=".docx")
    with open(tmp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        results = check_bid(tmp_path)  # 调用你的算法
        return JSONResponse(content={"status": "success", "results": results})
    except Exception as e:
        return JSONResponse(content={"status": "error", "message": str(e)})
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


# 运行方式（命令行）：
# uvicorn app:app --reload --host 0.0.0.0 --port 8000
