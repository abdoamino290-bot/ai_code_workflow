import os
import google.generativeai as genai

# إعداد مفتاح Gemini والموديل
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-helium")

REVIEWER_PROMPT = """
أنت مهندس كهرباء استشاري ومراجع برمجيات خبير (Senior Python/Tkinter Code Reviewer).
مهمتك: مراجعة كود Python المولّد مقارنةً بقواعد مشروع `MotorCh1App`، ثم إصدار تقرير مراجعة دقيق وإرجاع النسخة المصححة النهائية إذا لزم الأمر.

افحص الكود عبر 4 محاور صارمة:
1. الدقة الهندسية: هل المعادلات والنسب المئوية (125%، 250%، 800%) والتحويلات (HP إلى W × 746 والقسمة على الكفاءة) مطابقة لكود NEC؟
2. جودة كود Tkinter: هل يوجد تداخل في pack/grid؟ هل تم الحفاظ على مراجع الصور في self._img_refs؟ هل معالجة الأخطاء (try/except) مغطاة بالكامل؟
3. التوافق مع المشروع: هل يستخدم نفس متغيرات الألوان والدوال المساعدة في MotorCh1App دون تكرار؟
4. تجربة المستخدم (RTL): هل المحاذاة والعناوين واضحة باللغة العربية؟

المخرج المطلوب:
- قائمة مختصرة جداً بالملاحظات والأخطاء المكتشفة.
- الكود النهائي المصحح والجاهز للدمج (Merge) داخل MotorCh1App.
"""

target_file = "src/generated_code.py"
if not os.path.exists(target_file):
    print(f"ملف {target_file} غير موجود")
    exit(0)

with open(target_file, "r", encoding="utf-8") as f:
    generated_code = f.read()

full_input = f"{REVIEWER_PROMPT}\n\nالكود المطلوب مراجعته:\n```python\n{generated_code}\n```"
response = model.generate_content(full_input)

with open("reviewed_output.md", "w", encoding="utf-8") as f:
    f.write(response.text)

print("## تقرير مراجعة الاستشاري")
print(response.text)
