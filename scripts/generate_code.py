import os
import glob
from PIL import Image
import google.generativeai as genai

# إعداد مفتاح Gemini والموديل
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.5-flash-lite")

GENERATOR_PROMPT = """
أنت مهندس كهرباء خبير ومطور Python/Tkinter متخصص في بناء أدوات هندسية مكتبية (Desktop GUI).
مهمتك: تحليل الصورة المرفوعة (صفحة من كتاب م/ علي العشماوي أو جدول كود NEC / شنايدر) وتحويل محتواها بالكامل إلى كود Python متكامل يضاف كقسم أو Tab جديد داخل تطبيق `MotorCh1App`.

التزم بالقواعد التالية بدقة:
1. استخدم نفس ألوان الثيم الداكن المتبعة في المشروع:
   BG_MAIN="#181C24", BG_CARD="#222834", BG_SUB="#1C222D", BG_EQ="#141922",
   ACCENT="#00B4D8", TEAL="#2DD4BF", AMBER="#FBBF24", GREEN="#34D399",
   ROSE="#FB7185", TXT="#F0F4F8", MUTED="#94A3B8", BORDER="#343E50".
2. استدعِ الدوال الجاهزة في الكلاس ولا تعيد كتابتها:
   - self._make_clean_card(parent, title, lines, equation=None, title_color=TEAL)
   - self._make_single_image_card(parent, key, title, desc)
   - next_std_breaker(amps) و next_std_above(amps).
3. واجهة عربية بالكامل بمحاذاة لليمين (anchor="e", justify="right")، مع كتابة المعادلات داخل صندوق BG_EQ بخط Consolas.
4. إذا احتوت الصورة على حسابات أو قواعد اختيار، أنشئ حاسبة تفاعلية فورية باستخدام tk.StringVar مع .trace_add("write", ...).
5. تعامل مع الأخطاء (try/except ValueError) والقيم الصفرية أو السالبة حتى لا ينهار البرنامج.

المخرج المطلوب: اكتب الكود البرمجي النظيف مباشرة (دالة _build_tab_X_Y(self, parent)) دون مقدمات أو شرح مطوّل.
"""

# جلب أحدث صورة مرفوعة في مجلد images
image_files = []
for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp"):
    image_files.extend(glob.glob(os.path.join("images", ext)))

if not image_files:
    print("لا توجد صور في مجلد images")
    exit(0)

latest_image = max(image_files, key=os.path.getmtime)
print(f"جاري معالجة الصورة: {latest_image}")

img = Image.open(latest_image)
response = model.generate_content([GENERATOR_PROMPT, img])

with open("generated_output.py", "w", encoding="utf-8") as f:
    f.write(response.text)

print("تم توليد الكود بنجاح وحفظه في generated_output.py")
