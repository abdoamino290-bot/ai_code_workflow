import os
from google import genai

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    task_prompt = os.environ.get("TASK_PROMPT", "")

    if not api_key or not task_prompt:
        raise ValueError("GEMINI_API_KEY أو TASK_PROMPT غير موجود.")

    client = genai.Client(api_key=api_key)

    prompt = (
        f"أنت مهندس برمجيات محترف. اكتب كود Python نظيف وجاهز للتشغيل بناءً على المطلوب التالي.\n"
        f"المطلوب: {task_prompt}\n"
        f"أرجع الكود فقط بدون شرح أو علامات markdown (مثل ```python)."
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    code = response.text.strip()
    if code.startswith("```"):
        code = "\n".join(code.splitlines()[1:-1])

    os.makedirs("src", exist_ok=True)
    with open("src/generated_code.py", "w", encoding="utf-8") as f:
        f.write(code + "\n")

    print("تم توليد الكود وحفظه في src/generated_code.py بنجاح.")

if __name__ == "__main__":
    main()
