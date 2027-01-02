import os
import glob
from google import genai
from google.genai import types

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY غير موجود.")

    task_prompt = os.environ.get("TASK_PROMPT", "").strip()
    if not task_prompt:
        task_prompt = "حوّل محتوى الصورة المرفقة إلى تابة جديدة وأضفها داخل الكود الأساسي مع الحفاظ على جميع التابات القديمة كما هي دون حذف."

    # قراءة الكود الأساسي الحالي motor_app.py
    base_code = ""
    if os.path.exists("motor_app.py"):
        with open("motor_app.py", "r", encoding="utf-8") as f:
            base_code = f.read()

    # البحث عن أحدث صورة في مجلد images
    image_files = glob.glob("images/*.png") + glob.glob("images/*.jpg") + glob.glob("images/*.jpeg")
    if not image_files:
        raise FileNotFoundError("لا توجد صور داخل مجلد images/")
    
    latest_image_path = max(image_files, key=os.path.getctime)
    mime_type = "image/png" if latest_image_path.lower().endswith(".png") else "image/jpeg"

    with open(latest_image_path, "rb") as f:
        image_bytes = f.read()

    client = genai.Client(api_key=api_key)

    full_prompt = f"""
أنت مهندس برمجيات Python/Tkinter.
المطلوب: {task_prompt}

هذا هو الكود الأساسي الكامل الحالي لملف motor_app.py:
{base_code}

القواعد الإلزامية:
1. حافظ على كل التابات والدوال القديمة في الكود كما هي تماماً بدون أي حذف أو اختصار.
2. أضف التابة الجديدة المستخرجة من الصورة داخل القائمة (nav_items و builders) كتكملة للتابات الموجودة.
3. أعد الكود الكامل لملف motor_app.py جاهزاً للتشغيل مباشرة بدون أي شرح أو علامات markdown (```).
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            full_prompt
        ]
    )

    code = response.text.strip()
    if code.startswith("```python"):
        code = code[9:]
    elif code.startswith("```"):
        code = code[3:]
    if code.endswith("```"):
        code = code[:-3]

    os.makedirs("src", exist_ok=True)
    with open("src/generated_code.py", "w", encoding="utf-8") as f:
        f.write(code.strip())

    # تحديث ملف motor_app.py نفسه بالنسخة الجديدة الكاملة
    with open("motor_app.py", "w", encoding="utf-8") as f:
        f.write(code.strip())

    print(f"تم تحديث motor_app.py وإضافة محتوى الصورة: {latest_image_path}")

if __name__ == "__main__":
    main()
