import os
from google import genai

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY غير موجود.")

    code_path = "src/generated_code.py"
    if not os.path.exists(code_path):
        print("لا يوجد كود مولّد للمراجعة.")
        return

    with open(code_path, "r", encoding="utf-8") as f:
        code_content = f.read()

    client = genai.Client(api_key=api_key)

    prompt = (
        f"أنت مهندس برمجيات خبير (Code Reviewer). راجع كود Python التالي بدقة باللغة العربية، "
        f"واذكر أي أخطاء منطقية، ثغرات أمنية، أو تحسينات مقترحة للأداء وقابلية القراءة:\n\n"
        f"```python\n{code_content}\n```"
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    print("## ملاحظات المراجعة (Gemini)\n")
    print(response.text)

if __name__ == "__main__":
    main()
