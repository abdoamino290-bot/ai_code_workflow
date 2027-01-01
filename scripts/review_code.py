import os
from openai import OpenAI

def main():
    api_key = os.environ.get("EXTERNAL_LLM_API_KEY")
    if not api_key:
        raise ValueError("EXTERNAL_LLM_API_KEY غير موجود.")

    code_path = "src/generated_code.py"
    if not os.path.exists(code_path):
        print("لا يوجد كود مولّد للمراجعة.")
        return

    with open(code_path, "r", encoding="utf-8") as f:
        code_content = f.read()

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "system",
                "content": "أنت مهندس برمجيات خبير (Code Reviewer). راجع الكود التالي بدقة باللغة العربية، واذكر أي أخطاء منطقية، ثغرات أمنية، أو تحسينات مقترحة للأداء وقابلية القراءة."
            },
            {
                "role": "user",
                "content": f"راجع هذا الكود:\n\n```python\n{code_content}\n```"
            }
        ],
        stream=False
    )

    review = response.choices[0].message.content
    print("## ملاحظات المراجعة (DeepSeek)\n")
    print(review)

if __name__ == "__main__":
    main()
