import os
import re
from docx import Document
from docx.shared import Inches
from openai import OpenAI
from PIL import Image
import io
import base64

# 初始化 OpenAI 客户端
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.wlai.vip/v1"
)


def sanitize_filename(filename):
    """清理文件名，移除无效字符并限制长度"""
    # 移除 Windows 文件名中的非法字符
    invalid_chars = r'[<>:"/\\|?*]'
    filename = re.sub(invalid_chars, '', filename)
    # 替换空格为下划线
    filename = filename.replace(' ', '_')
    # 限制文件名长度（例如 100 个字符）
    filename = filename[:100]
    # 确保文件名不为空
    if not filename:
        filename = "unnamed_section"
    return filename


def validate_section_title(title, catalog):
    """使用 OpenAI API 验证标题是否匹配目录，返回 catalog 中的原始标题"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个文档分析助手。请判断给定的标题是否与提供的目录标题列表中的某个标题语义相近或匹配。"
                    "仅返回最匹配的目录标题（必须是列表中的原始标题），如果没有匹配则返回 None。"
                    "不要返回任何解释或额外文本。"
                )
            },
            {
                "role": "user",
                "content": f"目录标题列表：{catalog}\n当前标题：{title}"
            }
        ],
        max_tokens=50
    )
    matched_title = response.choices[0].message.content.strip()
    return matched_title if matched_title in catalog else None


def extract_images_from_paragraph(paragraph, doc):
    """从段落中提取图片数据"""
    images = []
    for run in paragraph.runs:
        for element in run._element:
            if element.tag.endswith('}drawing'):
                blip = element.find('.//a:blip',
                                    namespaces={'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'})
                if blip is not None:
                    image_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    image_part = doc.part.related_parts[image_rid]
                    images.append(image_part.blob)
    return images


def split_docx_by_catalog(temp_path_docx, catalog):
    """按目录分块 Word 文档并保存为单独文件"""
    # 确保输出目录存在
    output_dir = os.path.dirname(temp_path_docx)

    output_dir = 'F:\\Ubuntu\\招标\\zhao\\zhaobiao_ocr'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 读取 Word 文档
    doc = Document(temp_path_docx)
    sections = {}
    current_section = None
    current_content = []

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            # 使用 OpenAI API 验证是否为目录标题
            matched_title = validate_section_title(text, catalog)
            if matched_title:
                if current_section:
                    # 保存前一个分块
                    sections[current_section] = current_content
                    current_content = []
                current_section = matched_title
            # 添加段落内容
            current_content.append(('text', paragraph))
            # 提取图片
            images = extract_images_from_paragraph(paragraph, doc)
            for image in images:
                current_content.append(('image', image))

    # 保存最后一个分块
    if current_section and current_content:
        sections[current_section] = current_content

    # 为每个分块创建新的 Word 文件
    for section_title, content in sections.items():
        new_doc = Document()
        for item_type, item in content:
            if item_type == 'text':
                # 添加文字
                new_doc.add_paragraph(item.text, style=item.style)
            elif item_type == 'image':
                # 添加图片
                temp_image_path = "temp_image.jpg"
                with open(temp_image_path, "wb") as f:
                    f.write(item)
                new_doc.add_picture(temp_image_path, width=Inches(3.0))
                os.remove(temp_image_path)

        # 保存新文档，使用清理后的文件名
        sanitized_title = sanitize_filename(section_title)
        output_path = os.path.join(output_dir, f"{sanitized_title}.docx")
        new_doc.save(output_path)

    return sections


def main(temp_path_docx, catalog):
    """主函数：按目录分块并保存"""
    sections = split_docx_by_catalog(temp_path_docx, catalog)
    return sections


# 示例调用
if __name__ == "__main__":
    temp_path_docx = "F:\\Ubuntu\\招标\\zhao\\投标文件6.4_copy2.docx"
    catalog = [
        '投标承诺书', '设计费用清单', '法定代表人身份证明书', '法定代表人授权委托书',
        '**联合体协议书**（如适用）', '**联合体主办方证明书**（如适用）', '投标人概况',
        '投标人近年财务状况表', '投标人类似设计业绩表', '投标人近年发生的诉讼及仲裁情况',
        '项目负责人', '**主要专业设计负责人**（适用于设计团队招标）', '其他人员汇总表',
        '设计质量、进度、后期服务保证措施', '其他相关资料'
    ]
    main(temp_path_docx, catalog)
