from flask import Flask, request, render_template_string
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from io import BytesIO
from zhaobiao2.test1.app_copy2_4 import check_bid
from docx import Document
import os
from datetime import datetime  # 新增：导入datetime模块

app = Flask(__name__)
# 最大上传文件大小 200MB（保持原始配置）
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024

# 优化后的HTML模板
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>招标文件检查系统</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdn.jsdelivr.net/npm/font-awesome@4.7.0/css/font-awesome.min.css" rel="stylesheet">
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        primary: '#165DFF',
                        secondary: '#36CFC9',
                        success: '#52C41A',
                        warning: '#FAAD14',
                        danger: '#FF4D4F',
                        neutral: {
                            100: '#F5F7FA',
                            200: '#E5E6EB',
                            300: '#C9CDD4',
                            400: '#86909C',
                            500: '#4E5969',
                            600: '#272E3B',
                            700: '#1D2129',
                        }
                    },
                    fontFamily: {
                        inter: ['Inter', 'system-ui', 'sans-serif'],
                    },
                    boxShadow: {
                        'card': '0 4px 20px rgba(0, 0, 0, 0.08)',
                        'hover': '0 8px 30px rgba(0, 0, 0, 0.12)',
                    }
                },
            }
        }
    </script>
    <style type="text/tailwindcss">
        @layer utilities {
            .content-auto {
                content-visibility: auto;
            }
            .transition-custom {
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
            .table-shadow {
                box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
            }
        }
    </style>
</head>
<body class="bg-neutral-100 font-inter min-h-screen flex flex-col">
    <!-- 页面头部 -->
    <header class="bg-white shadow-sm sticky top-0 z-10">
        <div class="container mx-auto px-4 py-4 flex items-center justify-between">
            <div class="flex items-center space-x-2">
                <i class="fa fa-file-text-o text-primary text-2xl" aria-hidden="true"></i>
                <h1 class="text-[clamp(1.2rem,3vw,1.8rem)] font-bold text-neutral-700">招标文件检查系统</h1>
            </div>
            <div class="text-neutral-500 text-sm">
                <span>高效 | 精准 | 便捷</span>
            </div>
        </div>
    </header>

    <!-- 主要内容区 -->
    <main class="flex-grow container mx-auto px-4 py-8 md:py-12">
        <!-- 上传卡片 -->
        <div class="max-w-3xl mx-auto bg-white rounded-xl shadow-card p-6 md:p-8 mb-8 transition-custom hover:shadow-hover">
            <div class="text-center mb-6">
                <h2 class="text-[clamp(1.1rem,2vw,1.5rem)] font-semibold text-neutral-700 mb-2">上传招标文件</h2>
                <p class="text-neutral-500">支持 .docx 格式文件，系统将自动检查文档合规性</p>
            </div>

            <!-- 文件上传表单 -->
            <form method="POST" enctype="multipart/form-data" class="space-y-6">
                <!-- 文件上传区域 -->
                <div class="border-2 border-dashed border-neutral-300 rounded-lg p-8 text-center transition-custom hover:border-primary/70 hover:bg-primary/5">
                    <label for="file" class="cursor-pointer block">
                        <div class="flex flex-col items-center justify-center">
                            <i class="fa fa-cloud-upload text-4xl text-neutral-400 mb-4 transition-custom hover:text-primary" aria-hidden="true"></i>
                            <p class="text-neutral-600 mb-2">拖放文件到此处，或</p>
                            <span class="bg-primary text-white px-4 py-2 rounded-lg font-medium transition-custom hover:bg-primary/90 hover:shadow-md">
                                选择文件
                            </span>
                            <p class="mt-4 text-xs text-neutral-500">仅支持 .docx 格式文件，最大 200MB</p>
                        </div>
                        <input id="file" name="file" type="file" class="hidden" accept=".docx" required>
                    </label>
                </div>

                <!-- 提交按钮 -->
                <div class="flex justify-center">
                    <button type="submit" class="bg-primary hover:bg-primary/90 text-white font-medium py-3 px-8 rounded-lg shadow transition-custom flex items-center space-x-2 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-primary/50 focus:ring-offset-2">
                        <i class="fa fa-check-circle" aria-hidden="true"></i>
                        <span>开始检查</span>
                    </button>
                </div>
            </form>

            <!-- 错误信息显示 -->
            {% if error %}
            <div class="mt-6 bg-danger/10 border border-danger/20 rounded-lg p-4 flex items-start">
                <i class="fa fa-exclamation-circle text-danger mt-1 mr-3 text-lg" aria-hidden="true"></i>
                <p class="text-danger text-sm">{{ error }}</p>
            </div>
            {% endif %}
        </div>

        <!-- 结果显示区域 -->
        {% if results %}
        <div class="max-w-4xl mx-auto bg-white rounded-xl shadow-card overflow-hidden transition-custom hover:shadow-hover">
            <div class="bg-primary/5 border-b border-neutral-200 px-6 py-4">
                <div class="flex items-center justify-between">
                    <h2 class="text-lg font-semibold text-neutral-700 flex items-center">
                        <i class="fa fa-list-alt text-primary mr-2" aria-hidden="true"></i>
                        检查结果
                    </h2>
                    <span class="bg-primary/10 text-primary text-xs px-3 py-1 rounded-full">
                        共 {{ results|length }} 项
                    </span>
                </div>
            </div>

            <!-- 结果表格 -->
            <div class="overflow-x-auto">
                <table class="min-w-full divide-y divide-neutral-200 table-shadow">
                    <thead class="bg-white">
                        <tr>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-neutral-500 uppercase tracking-wider">条款号</th>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-neutral-500 uppercase tracking-wider">要求</th>
                            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-neutral-500 uppercase tracking-wider">结果</th>
                        </tr>
                    </thead>
                    <tbody class="bg-white divide-y divide-neutral-200">
                        {% for r in results %}
                        <tr class="hover:bg-neutral-50 transition-custom">
                            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-neutral-700">{{ r['条款号'] }}</td>
                            <td class="px-6 py-4 text-sm text-neutral-600 max-w-md">
                                <div class="line-clamp-2 md:line-clamp-none">{{ r['要求'] }}</div>
                            </td>
                            <td class="px-6 py-4 whitespace-nowrap">
                                {% if '通过' in r['结果'] or '符合' in r['结果'] %}
                                <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full bg-success/10 text-success">
                                    <i class="fa fa-check mr-1" aria-hidden="true"></i> {{ r['结果'] }}
                                </span>
                                {% elif '不通过' in r['结果'] or '不符合' in r['结果'] %}
                                <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full bg-danger/10 text-danger">
                                    <i class="fa fa-times mr-1" aria-hidden="true"></i> {{ r['结果'] }}
                                </span>
                                {% else %}
                                <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full bg-warning/10 text-warning">
                                    <i class="fa fa-exclamation mr-1" aria-hidden="true"></i> {{ r['结果'] }}
                                </span>
                                {% endif %}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>

            <!-- 结果操作区 -->
            <div class="bg-neutral-50 px-6 py-4 border-t border-neutral-200 flex justify-between items-center">
                <div class="text-sm text-neutral-500">
                    检查完成于: <span class="font-medium">{{ now.strftime('%Y-%m-%d %H:%M:%S') }}</span>
                </div>
                <button onclick="window.location.reload()" class="text-primary hover:text-primary/80 text-sm font-medium transition-custom flex items-center">
                    <i class="fa fa-refresh mr-1" aria-hidden="true"></i>
                    重新检查
                </button>
            </div>
        </div>
        {% endif %}
    </main>

    <!-- 页脚 -->
    <footer class="bg-white border-t border-neutral-200 py-6 mt-auto">
        <div class="container mx-auto px-4 text-center text-neutral-500 text-sm">
            <p>© 2025 招标文件检查系统 | 保持输入输出端不变的优化版本</p>
        </div>
    </footer>

    <!-- 加载状态脚本 -->
    <script>
        // 表单提交时显示加载状态
        document.querySelector('form').addEventListener('submit', function(e) {
            const submitBtn = this.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fa fa-spinner fa-spin mr-2"></i><span>检查中...</span>';
        });

        // 文件上传预览
        const fileInput = document.getElementById('file');
        fileInput.addEventListener('change', function() {
            const fileName = this.files[0]?.name;
            if (fileName) {
                console.log('已选择文件:', fileName);
            }
        });
    </script>
</body>
</html>'''

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    return render_template_string(HTML_TEMPLATE, error="上传文件太大，超过 200MB 限制", results=None), 413

@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    error = None
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        if uploaded_file:
            filename = secure_filename(uploaded_file.filename)
            if not filename.lower().endswith(".docx"):
                error = "只支持 .docx 文件"
            else:
                try:
                    file_stream = BytesIO(uploaded_file.read())
                    doc = Document(file_stream)
                    temp_path = f"temp_{filename}"
                    doc.save(temp_path)
                    results = check_bid(temp_path)
                    os.remove(temp_path)
                except Exception as e:
                    error = f"检查失败: {e}"
    return render_template_string(HTML_TEMPLATE, results=results, error=error, now=datetime.now())

if __name__ == "__main__":
    app.run(debug=True)