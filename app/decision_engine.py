import json

from langchain.output_parsers import StructuredOutputParser, ResponseSchema

from .ollama_client import generate
from .knowledge import retrieve_context


SCHEMAS = [
    ResponseSchema(
        name="decision_summary",
        description="ملخص موجز للمشكلة والقرار المطلوب باللغة العربية."
    ),
    ResponseSchema(
        name="alternatives_analysis",
        description="قائمة البدائل ومزايا وعيوب ومدى توافق كل بديل."
    ),
    ResponseSchema(
        name="criteria_comparison",
        description="مقارنة البدائل وفق معايير التقييم."
    ),
    ResponseSchema(
        name="risks",
        description="قائمة المخاطر والقيود المحتملة."
    ),
    ResponseSchema(
        name="missing_information",
        description="المعلومات الناقصة لاتخاذ القرار."
    ),
    ResponseSchema(
        name="recommended_option",
        description="اسم البديل المقترح أو أن المعلومات غير كافية."
    ),
    ResponseSchema(
        name="reasoning",
        description="أسباب التوصية والافتراضات وعدم اليقين."
    ),
    ResponseSchema(
        name="action_plan",
        description="قائمة خطوات عملية مرتبة."
    )
]

OUTPUT_PARSER = StructuredOutputParser.from_response_schemas(SCHEMAS)


def analyze_question(decision: dict, context_chunks: list) -> dict:
    """Answer a direct knowledge question using retrieved documents."""

    context = "\n\n---\n\n".join(context_chunks)

    prompt = f"""
أنت مساعد معرفي للطلاب.

المطلوب:
الإجابة عن سؤال المستخدم مباشرة، وليس تحويل السؤال إلى مقارنة قرارات.

قواعد مهمة:
1. أجب باللغة العربية.
2. ابدأ بالإجابة المباشرة.
3. اعتمد على مقتطفات قاعدة المعرفة فقط عند تقديم معلومات من المستندات.
4. لا تخترع معلومات غير موجودة في المصادر.
5. إذا لم تجد الإجابة في المقتطفات، قل إن المعلومات غير موجودة في قاعدة المعرفة.
6. وضح مصدر المعلومة عند توفره.
7. لا تنشئ بدائل أو توصية أو خطة قرار إلا إذا طلب المستخدم ذلك.

سؤال المستخدم:
{decision["question"]}

مقتطفات قاعدة المعرفة:
{context}

أجب بإيجاز ووضوح.
"""

    answer = generate(prompt)

    return {
        "analysis_type": "knowledge_question",
        "decision_summary": answer.strip(),
        "alternatives_analysis": [],
        "criteria_comparison": [],
        "risks": [],
        "missing_information": [],
        "recommended_option": "",
        "reasoning": answer.strip(),
        "action_plan": [],
        "_evidence_context": context_chunks,
        "_model": "Ollama",
    }


def analyze_decision(decision: dict) -> dict:

    context_chunks = retrieve_context(
        decision["question"] + " " +
        " ".join(decision["alternatives"])
    )

    # Detect direct knowledge questions.
    question = decision["question"].strip()

    direct_question_markers = (
        "ما المكتبة",
        "ما هو",
        "ما هي",
        "من هو",
        "من هي",
        "كم عدد",
        "متى",
        "أين",
        "اشرح",
        "عرف",
        "ما المقصود",
    )

    is_direct_question = (
        any(question.startswith(marker) for marker in direct_question_markers)
        and bool(context_chunks)
    )

    if is_direct_question:
        result = analyze_question(decision, context_chunks)

        result["_model_name"] = __import__(
            "app.config",
            fromlist=["OLLAMA_MODEL"]
        ).OLLAMA_MODEL

        return result

    context = (
        "\n\n---\n\n".join(context_chunks)
        if context_chunks
        else "لا توجد مستندات معرفة مرفوعة."
    )

    format_instructions = OUTPUT_PARSER.get_format_instructions()

    prompt = f"""
أنت مساعد لتحليل القرارات الأكاديمية والمهنية للطلاب.

مهمتك مساعدة الطالب على التفكير، وليس اتخاذ القرار بدلًا منه.

قواعد إلزامية:

1) أجب باللغة العربية الواضحة.
2) لا تخترع حقائق أو أسعارًا أو مواعيد أو إحصاءات أو مصادر.
3) افصل بين المعلومات الموجودة في وصف الطالب والمعلومات الموجودة في مقتطفات المعرفة والاستنتاجات.
4) إذا كانت المعلومات غير كافية، قل ذلك بوضوح.
5) لا تعتبر أي بديل أفضل لمجرد أنه مشهور.
6) لا تستخدم درجات رقمية أو أوزانًا غير مذكورة.
7) اعتبر المستندات سياقًا مساعدًا فقط.
8) لا تحول الافتراضات إلى حقائق.
9) أخرج JSON مطابقًا للتعليمات فقط.

بيانات القرار:

العنوان: {decision["title"]}

السؤال: {decision["question"]}

أهداف الطالب: {decision["goals"] or "لم يحدد"}

القيود: {decision["constraints"] or "لم يحدد"}

البدائل:
{json.dumps(decision["alternatives"], ensure_ascii=False)}

معايير التقييم:
{json.dumps(decision["criteria"], ensure_ascii=False) if decision["criteria"] else "لم يحدد"}

مقتطفات قاعدة المعرفة:
{context}

{format_instructions}
"""

    raw = generate(prompt)

    try:
        result = OUTPUT_PARSER.parse(raw)

    except Exception:
        start = raw.find("{")
        end = raw.rfind("}")

        if start < 0 or end <= start:
            raise ValueError(
                "النموذج لم يُرجع JSON صالحًا. حاول مرة أخرى."
            )

        result = json.loads(raw[start:end + 1])

    result["_evidence_context"] = context_chunks
    result["_model"] = "Ollama"

    result["_model_name"] = __import__(
        "app.config",
        fromlist=["OLLAMA_MODEL"]
    ).OLLAMA_MODEL

    return result

