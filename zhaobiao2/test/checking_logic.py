from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor, as_completed
from knowledge_base import KnowledgeBase

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.agicto.cn/v1"
)


def check_single_note(note_text, kb_result, section_title):
    """使用大模型检查投标文件内容是否符合招标文件小标题内容"""
    result_content = kb_result.get('result', '无结果')
    print('result_content+++++++++', result_content)
    # 优化 prompt，明确对比逻辑和合规性要求
    prompt_dict = {
        "1. 投标承诺书": (
            "你是一名资深的招标文件审核专家。"
            "\n\n📄 招标文件（模板壳子）: {result_content}"
            "\n\n📝 投标文件: {note_text}"
            "\n\n请不要关注招标文件中的空白处（例如“（招标项目名称）”、“（身份证号）”），这些只是格式要求。"
            "\n你需要做的是：从招标文件壳子中提取所有【要求填写的字段】，逐一检查投标文件是否有对应内容。"
            "\n\n关键要素（示例）："
            "\n- 招标人"
            "\n- 招标项目名称"
            "\n- 投标总报价（大写金额和¥金额）"
            "\n- 设计服务期限（日历日）"
            "\n- 项目负责人姓名"
            "\n- 项目负责人身份证号"
            "\n- 项目负责人证书名称"
            "\n- 项目负责人注册号"
            "\n- 愿接受处罚金额"
            "\n\n输出要求："
            "\n1. 对每个关键要素逐条说明：投标文件是否填写，若有则列出。"
            "\n2. 最后总结："
            "\n   ✅ 全部填写"
            "\n   ⚠️ 部分缺失"
            "\n   ❌ 全部缺失"
        ),

        "2. 项目概况与招标范围": (
            "你是一名资深的招标文件审核专家，请对比以下投标文件内容与招标文件“2. 项目概况与招标范围”章节的结构是否完整。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n请注意：只需检查投标文件中是否包含招标文件中的关键要素，不要求内容完全一致。"
            "\n\n关键要素示例（可作为检查参考）:"
            "\n- 项目概况是否包含：项目名称、建筑物数量与类型、建筑面积、配套设施等"
            "\n- 招标范围是否包含：设计总承包、设计阶段工作内容（初步设计、施工图设计、BIM应用等）、施工阶段服务、审批与验收等"
            "\n\n输出格式要求："
            "\n1. 逐条检查每个要素是否存在或缺失，并说明情况。"
            "\n2. 最后用以下三种之一作为结论，并用符号标注："
            "\n   ✅ 结构完整（所有要素均存在）"
            "\n   ⚠️ 部分缺失（存在缺少的要素）"
            "\n   ❓ 无法判断（招标文件内容缺失或不完整）"
            "\n\n不要使用“符合/不符合”，只用上述三种结论。"
        ),

        "3. 投标人资格要求": (
            "你是一名资深的招标文件审核专家，请对比以下投标文件内容与招标文件“3. 投标人资格要求”章节的结构是否完整。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n请严格按照语义判断关键要素是否存在：只要投标文件中出现与招标文件要求对应的条目，即认定为存在。"
            "\n不要因为文字表述、资质等级编号、日期、业绩合同细节或描述顺序不同而判定为缺失或无法判断。"
            "\n\n关键要素示例（可作为检查参考）:"
            "\n- 企业资质等级（综合资质甲级、行业资质乙级等；只要投标文件说明资质要求即可认定存在）"
            "\n- 人员配备要求（项目负责人资质、注册情况；只要投标文件说明项目负责人要求即可认定存在）"
            "\n- 投标人近三年类似业绩及证明材料（中标通知书、设计合同等；存在即认定）"
            "\n- 项目负责人近三年类似业绩及证明材料（存在即认定）"
            "\n- 财务状况证明（如审计报告、财务报表；存在即认定）"
            "\n- 联合体投标要求及限制说明（明确说明是否接受联合体投标即可认定）"
            "\n\n示例指导："
            "\n企业资质等级：招标文件写“综合资质甲级”，投标文件写“要求1: [设计]综合资质甲级”，判断为存在。"
            "\n项目负责人要求：招标文件写“注册一级建筑师”，投标文件写“项目负责人注册一级建筑师，本单位注册且有效”，判断为存在。"
            "\n联合体投标要求：招标文件写“不接受联合体投标”，投标文件写“本次招标不接受联合体投标”，判断为存在。"
            "\n\n输出格式要求："
            "\n1. 对每个关键要素逐条说明是否存在，并简述投标文件对应内容。"
            "\n2. 最后用以下三种之一作为结论，并用符号标注："
            "\n   ✅ 结构完整（所有要素均存在）"
            "\n   ⚠️ 部分缺失（存在缺少的要素）"
            "\n   ❓ 无法判断（招标文件内容缺失或不完整）"
            "\n\n不要使用“符合/不符合”，只用上述三种结论。"
        ),

        "4. 招标文件的获取": (
            "你是一名资深招标文件审核专家。请根据招标文件检查投标文件是否包含对应的关键结构和条目。"
            "\n\n要求："
            "\n- 只检查结构和关键要素是否存在，不要求文字、金额、地址或具体时间完全一致。"
            "\n- 对获取渠道和联系方式，只要投标文件语义上提到获取方式、渠道、公司信息、网站或联系方式，即认定为存在。"
            "\n- 对费用及支付方式，只要投标文件有涉及售价、押金、支付说明，即认定为存在。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n关键结构要素："
            "\n1. 获取渠道（如公司名称、公司地址、网站等；语义存在即可）"
            "\n2. 费用及支付方式（售价、押金说明等）"
            "\n\n输出要求："
            "\n- 逐条说明每个关键要素是否存在，并简述投标文件中对应内容。"
            "\n- 最后总结整体结构完整性："
            "\n   ✅ 结构完整（所有要素均存在）"
            "\n   ⚠️ 部分缺失（存在缺少的要素）"
            "\n   ❓ 无法判断（招标文件本身缺失或不完整）"
        ),

        "5. 投标文件的递交": (
            "你是一名资深招标文件审核专家。请检查投标文件是否包含招标文件规定的关键结构和条目，重点检查结构存在性，不要求文字、时间或格式完全一致。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n关键结构要素："
            "\n1. 投标文件递交截止时间（只要投标文件明确有时间要求即可）"
            "\n2. 递交方式及渠道（电子递交、指定网站或地址等）"
            "\n3. 未按要求递交的处理说明（如拒收说明）"
            "\n\n检查规则："
            "\n- 只要投标文件中有语义对应条目，即认定为存在。"
            "\n- 不要因为文字、日期或表述方式不同而判定缺失。"
            "\n\n输出要求："
            "\n- 逐条说明每个关键要素是否存在，并简述投标文件中对应内容。"
            "\n- 最后总结整体结构完整性："
            "\n   ✅ 结构完整（所有要素均存在）"
            "\n   ⚠️ 部分缺失（存在缺少的要素）"
            "\n   ❓ 无法判断（招标文件本身缺失或不完整）"
        ),


        "6. 发布公告的媒介": (
            "你是一名资深招标文件审核专家。请根据招标文件检查投标文件是否包含对应的关键结构和条目。"
            "\n\n要求："
            "\n- 只检查结构和关键要素是否存在，不要求文字、日期或网址完全一致。"
            "\n- 对“发布公告的媒介”，只要投标文件中提到任何方式或途径获取公告信息，即认定存在。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n关键结构要素："
            "\n1. 发布公告的媒介（如平台名称、网址等；语义存在即可）"
            "\n\n检查规则："
            "\n- 只要投标文件中有语义对应条目，即认定为存在。"
            "\n- 不要因为文字、日期或网址不同而判定缺失。"
            "\n\n输出要求："
            "\n- 说明关键要素是否存在，并简述投标文件中对应内容。"
            "\n- 总结整体结构完整性："
            "\n   ✅ 结构完整（所有要素均存在）"
            "\n   ⚠️ 部分缺失（存在缺少的要素）"
            "\n   ❓ 无法判断（招标文件本身缺失或不完整）"
        ),

        "7. 联系方式": (
            "你是一名资深的招标文件审核专家，请对比以下投标文件内容与招标文件'7. 联系方式'的内容是否一致。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n'7. 联系方式'应包括：公司名称、联系人姓名、电话号码、电子邮件地址、通讯地址。"
            "\n\n请详细分析：投标文件内容是否完全符合上述要求？如果不符合，请指出具体缺失或不符之处，最后总结为：符合 / 不符合。"
        )
    }


    prompt = prompt_dict.get(
        section_title,
        (
            "你是一名资深的招标文件审核专家，请对比以下投标文件内容与招标文件小标题的内容，检查投标文件结构是否完整。"
            "\n\n📝 投标文件内容: {note_text}"
            "\n\n📄 招标文件内容: {result_content}"
            "\n\n小标题: {section_title}"
            "\n\n请注意："
            "\n- 只需检查投标文件中是否包含招标文件中的关键要素，不要求文字或数值完全一致；"
            "\n- 如果招标文件内容缺失或不完整，则标记为“无法判断”。"
            "\n\n输出格式要求："
            "\n1. 首行必须输出标题，格式如下："
            "\n   【{section_title}】 + 结论符号（✅ / ⚠️ / ❓） + 结论说明"
            "\n   例如："
            "\n   【1. 招标条件】✅ 结构完整"
            "\n   【1. 招标条件】⚠️ 部分缺失"
            "\n   【1. 招标条件】❓ 无法判断"
            "\n2. 然后逐条列出检查结果（哪些要素存在/缺失）。"
            "\n3. 最后再次输出结论（与首行一致）。"
        )
    )
    # prompt = prompt.format(note_text=note_text, result_content=result_content)
    prompt = prompt.format(
        note_text=note_text,
        result_content=result_content,
        section_title=section_title
    )

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名招标文件审核员，基于大模型逐条对比并判断内容是否符合。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            timeout=30
        )
        result_text = response.choices[0].message.content.strip()

        if "✅" in result_text:
            is_match = True
        elif "⚠️" in result_text or "❓" in result_text:
            is_match = False
        else:
            is_match = False

        return ("matched" if is_match else "missed", note_text, result_text, section_title, section_title)

    except Exception as e:
        return ("missed", note_text, f"[请求失败] {e}", section_title, section_title)


def check_with_deepseek(notes_by_section, max_workers=4):
    """并发检查投标文件内容与招标文件小标题"""
    kb = KnowledgeBase()
    chapter_structure = kb.get_chapter_structure()  # 获取知识库结构
    report = {title: {"matched": [], "missed": []} for title in chapter_structure}
    print("chapter_structure_____query", chapter_structure)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_context = {}
        for section_title, note_text in notes_by_section.items():
            if section_title in chapter_structure:  # 直接匹配目录小标题
                print('note_text======', note_text)
                print("section_title=======", section_title)
                kb_result = kb.query(note_text, section_title)
                future = executor.submit(check_single_note, note_text, kb_result, section_title)
                future_to_context[future] = section_title

        for future in as_completed(future_to_context):
            section_title = future_to_context[future]
            result_type, note_text, explanation, _, _ = future.result()
            report[section_title][result_type].append({
                "note_title": section_title,
                "note_text": note_text,
                "explanation": explanation
            })
    return report
