# from openai import OpenAI
# from docx import Document
# from docx.shared import Pt
# from docx.text.paragraph import Paragraph
# import base64, os, gc
#
# # ========== 配置部分 ==========
# client = OpenAI(
#     api_key="YOUR_API_KEY",
#     base_url="https://api.agicto.cn/v1"
# )
#
# MODEL_NAME = "gpt-4o-mini"  # 支持图像输入的模型
#
# doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy2.docx"
# # doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
# output_path = f"output_with_ocr_llm_run2.docx"
#
# # ========== 打开 Word 文件 ==========
# doc = Document(doc_path)
# print("inline_shapes:", len(doc.inline_shapes))
#
# def find_paragraph_for_shape(shape, doc_part):
#     """在 XML 层找到图片所在的 Paragraph"""
#     el = shape._inline
#     while el is not None:
#         parent = getattr(el, 'getparent', lambda: None)()
#         if parent is None:
#             break
#         if parent.tag.endswith('p'):
#             return Paragraph(parent, doc_part)
#         el = parent
#     return None
#
# def ocr_with_llm(image_path):
#     """用大模型识别图片中的文字"""
#     with open(image_path, "rb") as f:
#         img_base64 = base64.b64encode(f.read()).decode("utf-8")
#
#     prompt = "请识别这张图片中包含的所有文字内容，按自然阅读顺序输出，不要解释。"
#     # prompt = "请尽量完整地识别出图片中的所有文字。如果文字内容包含身份证、票据、证件号等，请保留完整数字。"
#
#     resp = client.chat.completions.create(
#         model=MODEL_NAME,
#         messages=[
#             {
#                 "role": "user",
#                 "content": [
#                     {"type": "text", "text": prompt},
#                     {"type": "image_url", "image_url": f"data:image/png;base64,{img_base64}"}
#                 ]
#             }
#         ]
#     )
#     text = resp.choices[0].message.content.strip()
#     return text or "(未识别到文字)"
#
# # ========== 主循环 ==========
# for i, shape in enumerate(doc.inline_shapes):
#     try:
#         # 提取图片
#         rId = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
#         img_part = doc.part.related_parts[rId]
#         img_bytes = img_part.blob
#
#         temp_filename = f"temp_image_{i}.png"
#         with open(temp_filename, "wb") as f:
#             f.write(img_bytes)
#
#         # 识别图片
#         print(f"🧠 正在识别图片 {i} ...")
#         ocr_text = ocr_with_llm(temp_filename)
#
#         # 找到图片所在段落并插入文字
#         paragraph = find_paragraph_for_shape(shape, doc.part)
#         if paragraph is not None:
#             run = paragraph.add_run(f"\n—— OCR识别结果 ——\n{ocr_text}\n—— 识别结束 ——\n")
#             run.font.size = Pt(9)
#             print(f"✅ 图片 {i} 识别完成并插入。")
#         else:
#             print(f"⚠️ 图片 {i} 未找到 paragraph，跳过。")
#
#         os.remove(temp_filename)
#
#     except Exception as e:
#         print(f"⚠️ shape {i} 处理失败: {e}")
#
# gc.collect()
# doc.save(output_path)
# print(f"✅ 处理完成，结果保存为：{output_path}")








# from openai import OpenAI
# from docx import Document
# from docx.shared import Pt
# from docx.text.paragraph import Paragraph
# import base64, os, time, gc
#
# # ========== 1. 配置 ==========
# client = OpenAI(
#     api_key="sk-xxxx",  # ⚠️ 改成你自己的 key
#     base_url="https://api.agicto.cn/v1"
# )
# MODEL_NAME = "gpt-4o-mini"  # 需确认支持图像输入
#
# doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy2.docx"
# output_path = r"output_with_api_text.docx"
#
#
# # ========== 2. 辅助函数 ==========
# def find_paragraph_for_shape(shape, doc_part):
#     """找到图片所在段落"""
#     el = shape._inline
#     while el is not None:
#         parent = getattr(el, "getparent", lambda: None)()
#         if parent is None:
#             break
#         if parent.tag.endswith("p"):
#             return Paragraph(parent, doc_part)
#         el = parent
#     return None
#
#
# def ocr_with_api(image_path):
#     """使用大模型API识别图片"""
#     with open(image_path, "rb") as f:
#         img_base64 = base64.b64encode(f.read()).decode("utf-8")
#
#     prompt = (
#         "请识别图片中的所有文字内容，保持自然阅读顺序。"
#         "输出纯文字，不要解释，不要省略数字、证件号或票据号码。"
#     )
#
#     try:
#         resp = client.chat.completions.create(
#             model=MODEL_NAME,
#             messages=[
#                 {
#                     "role": "user",
#                     "content": [
#                         {"type": "text", "text": prompt},
#                         {"type": "image_url", "image_url": f"data:image/png;base64,{img_base64}"},
#                     ],
#                 }
#             ],
#         )
#
#         text = resp.choices[0].message.content
#         if text is None or len(text.strip()) == 0:
#             return "(未识别到文字或模型不支持图片)"
#         return text.strip()
#
#     except Exception as e:
#         return f"(API 调用失败: {e})"
#
#
# # ========== 3. 主逻辑 ==========
# doc = Document(doc_path)
# print(f"📄 文档图片数量: {len(doc.inline_shapes)}")
#
# for i, shape in enumerate(doc.inline_shapes):
#     try:
#         # 提取图片二进制
#         rId = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
#         img_part = doc.part.related_parts[rId]
#         img_bytes = img_part.blob
#         temp_filename = f"temp_image_{i}.png"
#
#         with open(temp_filename, "wb") as f:
#             f.write(img_bytes)
#
#         print(f"🧠 正在识别第 {i + 1} 张图片 ...")
#         ocr_text = ocr_with_api(temp_filename)
#
#         # 插入文字到对应位置
#         paragraph = find_paragraph_for_shape(shape, doc.part)
#         if paragraph is not None:
#             run = paragraph.add_run(f"\n—— 识别结果 ——\n{ocr_text}\n—— 识别结束 ——\n")
#             run.font.size = Pt(9)
#             print(f"✅ 图片 {i + 1} 识别完成。")
#         else:
#             print(f"⚠️ 图片 {i + 1} 未找到段落。")
#
#         os.remove(temp_filename)
#         time.sleep(1)  # 防止API请求过快被限流
#
#     except Exception as e:
#         print(f"⚠️ 图片 {i + 1} 处理失败: {e}")
#
# gc.collect()
# doc.save(output_path)
# print(f"✅ 处理完成！结果保存为：{output_path}")


from openai import OpenAI
from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph
import base64, os, gc, shutil, json
from datetime import datetime
import logging
import tempfile

# ========== 配置日志 ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ocr_processing.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ========== 配置部分 ==========
from config_loader import get_openai_client

# 从配置文件读取 OpenAI 客户端配置
client = get_openai_client()

MODEL_NAME = "gpt-4o-mini"

doc_path = r"F:/Ubuntu/招标/zhao/投标文件6.4_copy.docx"
output_path = r"output_with_ocr_llm_2.docx"


# ========== 备份原始文档 ==========
def backup_document():
    """备份原始文档"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = f"{doc_path}_backup_{timestamp}.docx"
        shutil.copy2(doc_path, backup_path)
        logger.info(f"📋 已备份原始文档到: {backup_path}")
        return backup_path
    except Exception as e:
        logger.error(f"备份失败: {e}")
        return None


# ========== 修复的OCR函数 ==========
def ocr_with_llm(image_path):
    """用大模型识别图片中的文字 - 增强版错误处理"""
    try:
        with open(image_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode("utf-8")

        prompt = "请尽量完整地识别出图片中的所有文字。如果文字内容包含身份证、票据、证件号等，请保留完整数字。"

        resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}
                    ]
                }
            ],
            max_tokens=2000,
            temperature=0.1
        )

        # 检查响应结构
        if not resp or not hasattr(resp, 'choices') or not resp.choices:
            logger.error("API响应异常: 无choices")
            return "(API响应异常: 无choices)"

        choice = resp.choices[0]
        if not choice.message or not hasattr(choice.message, 'content'):
            logger.error("API响应异常: 无message.content")
            return "(API响应异常: 无message内容)"

        text = choice.message.content.strip()
        logger.info(f"OCR识别成功，文本长度: {len(text)}")
        return text or "(未识别到文字)"

    except Exception as e:
        logger.error(f"OCR识别失败: {e}", exc_info=True)
        return f"(OCR识别失败: {str(e)})"


# ========== 安全提取图片 ==========
def safe_extract_image(shape, doc_part):
    """安全提取图片，修复lxml警告"""
    try:
        if shape._inline is None:
            return None, "no inline"

        graphic = getattr(shape._inline, 'graphic', None)
        if graphic is None:
            return None, "no graphic"

        graphic_data = getattr(graphic, 'graphicData', None)
        if graphic_data is None:
            return None, "no graphicData"

        pic = getattr(graphic_data, 'pic', None)
        if pic is None:
            return None, "no pic"

        blip_fill = getattr(pic, 'blipFill', None)
        if blip_fill is None:
            return None, "no blipFill"

        blip = getattr(blip_fill, 'blip', None)
        if blip is None:
            return None, "no blip"

        embed = getattr(blip, 'embed', None)
        if embed is None:
            return None, "no embed"

        related_parts = getattr(doc_part, 'related_parts', {})
        if embed not in related_parts:
            return None, f"rId {embed} not in related_parts"

        img_part = related_parts[embed]
        if not hasattr(img_part, 'blob') or img_part.blob is None:
            return None, "no blob or blob is None"

        return img_part.blob, None

    except Exception as e:
        logger.error(f"提取图片异常: {e}", exc_info=True)
        return None, str(e)


# ========== 检查文档中是否已处理该图片 ==========
def is_image_processed(doc, image_index):
    """检查文档中是否已包含该图片的OCR结果"""
    ocr_marker = f"OCR识别结果（图片{image_index}）"
    # 遍历所有段落检查
    for paragraph in doc.paragraphs:
        if ocr_marker in paragraph.text:
            return True
    return False


# ========== 找到图片所在段落 ==========
def find_paragraph_for_shape(shape, doc_part):
    """改进的段落查找方法"""
    try:
        el = shape._inline
        while el is not None:
            parent = getattr(el, 'getparent', lambda: None)()
            if parent is None:
                break
            if hasattr(parent, 'tag') and parent.tag.endswith('p'):
                try:
                    return Paragraph(parent, doc_part)
                except:
                    pass
            el = parent
    except Exception as e:
        logger.warning(f"查找段落失败: {e}")
    return None


# ========== 插入OCR文本 ==========
def insert_ocr_text(doc, ocr_text, image_index):
    """插入OCR文本到文档中"""
    try:
        # 策略1: 尝试在文档末尾添加（最安全）
        new_paragraph = doc.add_paragraph()
        new_paragraph.add_run(f"\n\n=== OCR识别结果（图片{image_index}） ===\n{ocr_text}\n=== 识别结束 ===\n")
        # 设置字体大小
        for run in new_paragraph.runs:
            run.font.size = Pt(9)
        new_paragraph.paragraph_format.space_after = Pt(12)
        return True

    except Exception as e:
        logger.error(f"插入文本失败: {e}")
        return False


# ========== 主处理函数 ==========
def process_document():
    """处理文档的主函数"""
    # 备份文档
    backup_path = backup_document()

    # 打开文档
    global doc
    doc = Document(doc_path)
    logger.info(f"📄 文档加载完成，inline_shapes数量: {len(doc.inline_shapes)}")

    processed_count = 0
    skipped_count = 0
    error_count = 0

    # 创建临时目录
    temp_dir = tempfile.mkdtemp()

    try:
        # 主循环 - 先转换为列表避免迭代中修改问题
        shapes = list(doc.inline_shapes)
        logger.info(f"开始处理 {len(shapes)} 个图片")

        for i, shape in enumerate(shapes):
            try:
                logger.info(f"处理图片 {i + 1}/{len(shapes)}")

                # 检查是否已处理
                if is_image_processed(doc, i):
                    logger.info(f"⏭️ 图片 {i} 已处理，跳过")
                    skipped_count += 1
                    continue

                # 安全提取图片
                img_bytes, error = safe_extract_image(shape, doc.part)
                if img_bytes is None:
                    logger.warning(f"⚠️ shape {i} 提取失败: {error}")
                    error_count += 1
                    continue

                # 保存临时图片
                temp_filename = os.path.join(temp_dir, f"temp_image_{i}.png")
                with open(temp_filename, "wb") as f:
                    f.write(img_bytes)

                # OCR识别
                logger.info(f"🧠 正在识别图片 {i} ...")
                ocr_text = ocr_with_llm(temp_filename)

                # 插入文本
                if insert_ocr_text(doc, ocr_text, i):
                    processed_count += 1
                    logger.info(f"✅ 图片 {i} 识别并插入成功")
                else:
                    logger.error(f"❌ 图片 {i} 插入失败")
                    error_count += 1

                # 定期保存
                if (i + 1) % 5 == 0:  # 每5个保存一次
                    doc.save(output_path)
                    logger.info(f"📝 已保存进度: {i + 1} 个图片处理完成")

            except Exception as e:
                logger.error(f"❌ shape {i} 处理失败: {e}", exc_info=True)
                error_count += 1
                continue

        # 最终保存
        doc.save(output_path)
        logger.info(f"💾 最终保存完成：{output_path}")

    except Exception as e:
        logger.error(f"处理过程中异常: {e}", exc_info=True)
        return False
    finally:
        # 清理临时目录
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
            logger.info(f"🧹 已清理临时目录: {temp_dir}")
        except:
            pass

    logger.info(f"📊 统计: 处理{processed_count}个，跳过{skipped_count}个，错误{error_count}个")
    return True


# ========== 运行主程序 ==========
if __name__ == "__main__":
    try:
        success = process_document()
        if success:
            print("🎉 文档处理完成！")
            print(f"📋 详细日志保存在 ocr_processing.log")
            print(f"💾 输出文件: {output_path}")
        else:
            print("❌ 文档处理失败，请查看日志")
    except KeyboardInterrupt:
        logger.info("用户中断处理")
        print("🛑 处理被用户中断")
    except Exception as e:
        logger.error(f"程序异常: {e}", exc_info=True)
        print(f"💥 程序异常: {e}")
    finally:
        gc.collect()
        print("🧹 内存清理完成")
