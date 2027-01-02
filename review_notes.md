## ناتج تشغيل الكود
```text
  File "/home/runner/work/ai_code_workflow/ai_code_workflow/src/generated_code.py", line 1378
    def _build_tab_2.11(self, parent):
                    ^^^
SyntaxError: expected '('
```

## تقرير مراجعة الاستشاري
### تقرير المراجعة المختصر (4 محاور)

#### 1. الدقة الهندسية (NEC)
* **حساب بريكر مجموعة المواتير (2.11):** تم استخدام القيمة الخام `m_flc * 2.5` بدلاً من **القيمة القياسية المختارة لأكبر موتور** حسب نص **NEC 430.62(A)** (`largest_std = next_std_breaker(m_flc * 2.5)`). كما أن دالة `next_std_below_or_equal` كانت تُرجع `15 A` حتى لو كان الإجمالي أقل من `15 A`، وتم تصحيح ذلك.
* **تعارض تقريب القواطع القياسية (2.6 / 2.7 مقابل 2.9):** في التبويبين `2.6` و`2.7` استُخدمت `next_std_breaker` (`>=`)، بينما في `2.9` استُخدمت `next_std_above` (`>`) لقاطعي MCP وMPCB؛ تم التوحيد على `next_std_breaker` وتوضيح افتراض `FLC >= Nameplate` في `2.9`.
* **ضبط MCP (2.10):** تم إغفال خيار `1100%` من القائمة المنسدلة، وخلط المصطلح بين **NEMA Design B Energy-Efficient** (التعبير الدقيق في **NEC 430.52(C)(3)**) و`Class B`، وتم توضيح الفرق وإضافة خيار `1100%` مع تحديث النسبة حسب الفئة.
* **سقف القواطع القياسية (`STD_BREAKERS`):** كانت القائمة تنتهي عند `3000 A` وتُرجعه بصمت عند تجاوزه؛ تم توسيعها حتى `6000 A` وفق **NEC 240.6(A)** مع إرجاع تنبيه واضح عند التجاوز أو القيم غير الصالحة.
* **الرسائل الصامتة:** كانت الحاسبات (`1.3`، `1.6`، `2.5`، `2.6`، `2.7`، `2.8`، `2.10`، `2.11`) تنفّذ `return` بصمت عند إدخال قيم خاطئة أو سالبة مما يُبقي نتائج قديمة خطرة على الشاشة.

#### 2. جودة كود Tkinter
* **خطأ نحوي قاتل (SyntaxError):** وجود دالة باسم `def _build_tab_2.11(self, parent):` (نقطة داخل اسم الدالة)، وتم حذفها.
* **تغطية الأخطاء والصور:** غياب `try/except` حول فتح وحفظ وحذف الصور (`Image.open`, `shutil.copy2`, `os.remove`). كما أن حذف الصورة القديمة قبل النسخ قد يُفقدها عند الفشل أو عند اختيار نفس الملف من مجلد `tables`. وعدم استخدام `with Image.open(...)` قد يبقي الملف مقفلاً على Windows. تم إضافة `getattr(Image, "Resampling", Image).LANCZOS` للتوافق مع إصدارات Pillow المختلفة.
* **استقرار المراجع والتمرير:** مراجع الصور محفوظة بشكل سليم في `self._img_refs`، ولا يوجد تداخل بين `pack` و`grid`. تمت إضافة فحص `canvas.winfo_exists()` لحماية حدث عجلة الماوس من `TclError`.

#### 3. التوافق مع المشروع وإزالة التكرار
* نقل `next_std_below_or_equal` إلى مستوى الوحدة بجوار `next_std_breaker` و`next_std_above`.
* توحيد منطق البحث عن الصور وتحميلها وحفظها في ثلاث دوال مساعدة (`_find_table_image`, `_load_tk_image`, `_save_table_image`) بدلاً من تكرارها بين `_make_single_image_card` و`_build_tab_1_4`.
* توحيد مظهر `ttk.Entry` و`ttk.Combobox` عبر `ttk.Style` ليتوافق مع الثيم الداكن (Dark/Teal).

#### 4. تجربة المستخدم (RTL)
* **تعارض الترقيم:** عنوان بطاقة `2.10` كان `2.11` وعنوان بطاقة `2.11` كان `2.12` — تم تصحيحها.
* **أخطاء لغوية:** `"عملت الكود"` ← `"عمل الكود"`، `"تتعواد الخطوة"` ← `"تُتَّبع الخطوة"`، `"مش طول، مش الأعلى"` ← `"مش الأعلى"`.
* **عرض الخطوط والمحاذاة:** استبدال خط `Consolas` بخط `Segoe UI` للنصوص العربية المختلطة في `2.9` و`2.11` مع تفعيل `justify="right"` و`anchor="e"`، وتوضيح `(3-Phase)` في الحاسبات الثلاثية الأوجه.

---

### الكود النهائي المصحح والجاهز للدمج (`MotorCh1App`)

```python
# -*- coding: utf-8 -*-
import math
import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ألوان الثيم (Dark / Teal)
BG_MAIN = "#181C24"
BG_CARD = "#222834"
BG_SUB  = "#1C222D"
BG_SIDE = "#141820"
BG_EQ   = "#141922"
ACCENT  = "#00B4D8"
TEAL    = "#2DD4BF"
AMBER   = "#FBBF24"
GREEN   = "#34D399"
ROSE    = "#FB7185"
TXT     = "#F0F4F8"
MUTED   = "#94A3B8"
BORDER  = "#343E50"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TABLES_DIR = os.path.join(BASE_DIR, "tables")
IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

# القيم القياسية للقواطع (NEC 240.6(A) Standard Breakers)
STD_BREAKERS = [
    15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
    110, 125, 150, 175, 200, 225, 250, 300, 350, 400,
    450, 500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500,
    3000, 4000, 5000, 6000
]

def next_std_breaker(amps):
    """أقرب قيمة قياسية أكبر من أو تساوي القيمة المطلوبة (None إذا تجاوزت 6000A)"""
    for b in STD_BREAKERS:
        if b >= amps:
            return b
    return None

def next_std_above(amps):
    """القيمة القياسية الأعلى مباشرة فوق الرقم (None إذا تجاوزت 6000A)"""
    for b in STD_BREAKERS:
        if b > amps:
            return b
    return None

def next_std_below_or_equal(amps):
    """القيمة القياسية الأقل أو المساوية للرقم (None إذا كانت أقل من 15A)"""
    if amps < STD_BREAKERS[0]:
        return None
    best = STD_BREAKERS[0]
    for b in STD_BREAKERS:
        if b <= amps:
            best = b
        else:
            break
    return best

def fmt_breaker(val, fallback="> 6000 A"):
    return f"{val} A" if val is not None else fallback


class MotorCh1App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("م/ علي العشماوي — المرجع التفاعلي للمواتير")
        self.geometry("1180x840")
        self.configure(bg=BG_MAIN)

        self._img_refs = {}
        self._current_table_key = None
        try:
            os.makedirs(TABLES_DIR, exist_ok=True)
        except OSError as exc:
            messagebox.showwarning("تنبيه", f"تعذر إنشاء مجلد الجداول:\n{exc}")

        self._configure_styles()
        self._build_header()
        self._build_main_layout()

    def _configure_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Dark.TEntry",
            fieldbackground=BG_EQ,
            foreground=ACCENT,
            insertcolor=TXT,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=4
        )
        style.configure(
            "Dark.TCombobox",
            fieldbackground=BG_EQ,
            background=BG_CARD,
            foreground=TXT,
            arrowcolor=ACCENT,
            bordercolor=BORDER,
            padding=4
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", BG_EQ)],
            foreground=[("readonly", TXT)],
            selectbackground=[("readonly", BG_EQ)],
            selectforeground=[("readonly", ACCENT)],
        )

    def _build_header(self):
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=20, pady=(12, 6))
        tk.Label(
            hdr, text="المرجع التفاعلي للمواتير — كتاب م/ علي العشماوي",
            font=("Segoe UI", 16, "bold"), fg=ACCENT, bg=BG_MAIN
        ).pack(side="right")

    # ==========================================================
    # دوال مساعدة مشتركة (بطاقات + صور + تمرير)
    # ==========================================================
    def _find_table_image(self, key):
        for ext in IMG_EXTS:
            p = os.path.join(TABLES_DIR, key + ext)
            if os.path.exists(p):
                return p
        return None

    def _load_tk_image(self, path, max_w=820):
        """يعيد (tk_img, error_message)"""
        try:
            if HAS_PIL:
                resample = getattr(Image, "Resampling", Image).LANCZOS
                with Image.open(path) as im:
                    if im.width > max_w:
                        ratio = max_w / float(im.width)
                        im = im.resize((max_w, max(1, int(im.height * ratio))), resample)
                    else:
                        im = im.copy()
                return ImageTk.PhotoImage(im), None
            if path.lower().endswith((".jpg", ".jpeg", ".webp")):
                return None, "لعرض صور JPG / WEBP يرجى تثبيت Pillow بالأمر:\npip install pillow"
            return tk.PhotoImage(file=path), None
        except Exception as exc:
            return None, f"تعذر فتح الصورة:\n{exc}"

    def _save_table_image(self, key, title):
        src = filedialog.askopenfilename(
            title=f"اختر صورة {title}",
            filetypes=[("صور", "*.png *.jpg *.jpeg *.bmp *.webp"), ("كل الملفات", "*.*")]
        )
        if not src:
            return False
        ext = os.path.splitext(src)[1].lower() or ".png"
        dst = os.path.join(TABLES_DIR, key + ext)
        try:
            os.makedirs(TABLES_DIR, exist_ok=True)
            if os.path.abspath(src) != os.path.abspath(dst):
                shutil.copy2(src, dst)
            for old_ext in IMG_EXTS:
                if old_ext == ext:
                    continue
                old_p = os.path.join(TABLES_DIR, key + old_ext)
                if os.path.exists(old_p):
                    os.remove(old_p)
            messagebox.showinfo("تم الحفظ", f"تم إضافة وحفظ صورة {title} تلقائياً!")
            return True
        except Exception as exc:
            messagebox.showerror("خطأ في الحفظ", f"تعذر حفظ صورة {title}:\n{exc}")
            return False

    def _make_clean_card(self, parent, title, lines, equation=None, title_color=TEAL):
        card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=12)
        card.pack(fill="x", padx=24, pady=6)

        tk.Label(
            card, text=title,
            font=("Segoe UI", 12, "bold"),
            fg=title_color, bg=BG_CARD, anchor="e", justify="right"
        ).pack(fill="x", pady=(0, 6))

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", pady=(0, 8))

        for line in lines:
            tk.Label(
                card, text=line,
                font=("Segoe UI", 11),
                fg=TXT, bg=BG_CARD, anchor="e", justify="right"
            ).pack(fill="x", pady=2)

        if equation:
            eq_box = tk.Frame(card, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=8)
            eq_box.pack(fill="x", pady=(8, 2))
            tk.Label(
                eq_box, text=equation,
                font=("Consolas", 11, "bold"),
                fg=AMBER, bg=BG_EQ, justify="center"
            ).pack()

        return card

    def _make_single_image_card(self, parent, key, title, desc):
        """كارت لإضافة وعرض صورة جدول واحد مع الحفظ التلقائي داخل tables"""
        card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=16, pady=12)
        card.pack(fill="x", padx=24, pady=8)

        hdr = tk.Frame(card, bg=BG_CARD)
        hdr.pack(fill="x", pady=(0, 6))

        tk.Label(
            hdr, text=f"{title} — {desc}",
            font=("Segoe UI", 11, "bold"), fg=TEAL, bg=BG_CARD, anchor="e"
        ).pack(side="right")

        img_lbl = tk.Label(card, bg=BG_EQ, fg=MUTED, font=("Segoe UI", 10), pady=10)
        img_lbl.pack(fill="x", pady=(6, 2))

        def refresh_img():
            path = self._find_table_image(key)
            if not path:
                img_lbl.config(
                    image="",
                    text=f"لم يتم إضافة صورة {title} بعد — اضغط زر (+ اختر صورة) لإضافتها وحفظها تلقائياً."
                )
                return
            tk_img, err = self._load_tk_image(path, max_w=820)
            if err:
                img_lbl.config(image="", text=err)
                return
            self._img_refs[key] = tk_img
            img_lbl.config(image=tk_img, text="")

        def pick_img():
            if self._save_table_image(key, title):
                refresh_img()

        tk.Button(
            hdr, text="  + اختر صورة  ",
            command=pick_img,
            bg=GREEN, fg="#0F172A", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=3, cursor="hand2"
        ).pack(side="left")

        refresh_img()

    def _make_scrollable(self, parent):
        canvas = tk.Canvas(parent, bg=BG_SUB, highlightthickness=0)
        v_scroll = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG_SUB)

        inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def on_canvas_configure(e):
            canvas.itemconfig(win_id, width=e.width)

        canvas.bind("<Configure>", on_canvas_configure)
        canvas.configure(yscrollcommand=v_scroll.set)

        v_scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        def on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def bind_wheel(_):
            canvas.bind_all("<MouseWheel>", on_mousewheel)

        def unbind_wheel(_):
            try:
                canvas.unbind_all("<MouseWheel>")
            except tk.TclError:
                pass

        canvas.bind("<Enter>", bind_wheel)
        canvas.bind("<Leave>", unbind_wheel)

        return inner

    def _build_section_with_menu(self, section_frame, nav_items, builders):
        menu_frame = tk.Frame(section_frame, bg=BG_SUB)
        pages = {}

        menu_scroll = self._make_scrollable(menu_frame)

        tk.Label(
            menu_scroll,
            text="اختر العنوان الفرعي للدخول إلى الشرح والأدوات",
            font=("Segoe UI", 14, "bold"), fg=TXT, bg=BG_SUB
        ).pack(pady=(20, 12))

        def show_menu():
            for p in pages.values():
                p.pack_forget()
            menu_frame.pack(fill="both", expand=True)

        def open_page(key):
            menu_frame.pack_forget()
            for p in pages.values():
                p.pack_forget()
            pages[key].pack(fill="both", expand=True)

        for key, title, subtitle in nav_items:
            card = tk.Frame(menu_scroll, bg=BG_CARD, bd=1, relief="solid", padx=20, pady=10, cursor="hand2")
            card.pack(fill="x", padx=70, pady=5)

            btn = tk.Button(
                card, text=title,
                command=lambda k=key: open_page(k),
                bg=BG_CARD, fg=TEAL, activebackground=BG_CARD, activeforeground=ACCENT,
                font=("Segoe UI", 12, "bold"), relief="flat", anchor="e", cursor="hand2"
            )
            btn.pack(fill="x")

            lbl = tk.Label(
                card, text=subtitle,
                font=("Segoe UI", 10), fg=MUTED, bg=BG_CARD, anchor="e", cursor="hand2"
            )
            lbl.pack(fill="x", pady=(1, 0))

            card.bind("<Button-1>", lambda e, k=key: open_page(k))
            lbl.bind("<Button-1>", lambda e, k=key: open_page(k))

            page = tk.Frame(section_frame, bg=BG_SUB)
            top_bar = tk.Frame(page, bg=BG_CARD, bd=1, relief="solid", padx=14, pady=8)
            top_bar.pack(fill="x", padx=18, pady=(12, 6))

            tk.Button(
                top_bar, text="  رجوع للقائمة ←  ",
                command=show_menu,
                bg=ACCENT, fg="#0F172A", font=("Segoe UI", 10, "bold"),
                relief="flat", padx=12, pady=4, cursor="hand2"
            ).pack(side="left")

            tk.Label(
                top_bar, text=title,
                font=("Segoe UI", 13, "bold"), fg=TEAL, bg=BG_CARD
            ).pack(side="right")

            body_container = tk.Frame(page, bg=BG_SUB)
            body_container.pack(fill="both", expand=True)

            if key == "1.4":
                builders[key](body_container)
            else:
                scroll_body = self._make_scrollable(body_container)
                builders[key](scroll_body)
                tk.Frame(scroll_body, bg=BG_SUB, height=28).pack()

            pages[key] = page

        tk.Frame(menu_scroll, bg=BG_SUB, height=24).pack()
        show_menu()
        return show_menu

    def _build_main_layout(self):
        wrapper = tk.Frame(self, bg=BG_MAIN)
        wrapper.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        main_sidebar = tk.Frame(wrapper, bg=BG_SIDE, width=250, bd=1, relief="solid")
        main_sidebar.pack(side="right", fill="y", padx=(10, 0))
        main_sidebar.pack_propagate(False)

        content_area = tk.Frame(wrapper, bg=BG_SUB, bd=1, relief="solid")
        content_area.pack(side="left", fill="both", expand=True)

        tk.Label(
            main_sidebar, text="الأقسام الرئيسية",
            font=("Segoe UI", 12, "bold"), fg=MUTED, bg=BG_SIDE,
            anchor="e", padx=14, pady=14
        ).pack(fill="x")
        tk.Frame(main_sidebar, bg=BORDER, height=1).pack(fill="x", padx=10, pady=(0, 10))

        # القسم 1
        self.sec1_frame = tk.Frame(content_area, bg=BG_SUB)
        sec1_nav = [
            ("1.1", "1.1 القدرة المكتوبة على اللوحة", "الفرق بين قدرة الخرج والدخل ومحول القدرة"),
            ("1.2", "1.2 تيار النيم بليت", "لماذا لا نعتمد على تيار اللوحة في الحماية"),
            ("1.3", "1.3 الحساب الصح بيبدأ من قدرة الدخل", "المعادلات + مثال 1 + حاسبة المقارنة التفاعلية"),
            ("1.4", "1.4 جداول NEC لتيار الحمل الكامل", "عرض وحفظ صور جداول الكود الأمريكي"),
            ("1.5", "1.5 الحالات اللي بيتستخدم فيها تيار النيم بليت", "الحالات الخمسة + حاسبة قاعدة ضرب الجدول في 1.5"),
            ("1.6", "1.6 الغلط اللي بيتكرر في الحساب", "خطوات الحساب الصحيحة بالترتيب + حاسبة تفاعلية"),
        ]
        sec1_builders = {
            "1.1": self._build_tab_1_1,
            "1.2": self._build_tab_1_2,
            "1.3": self._build_tab_1_3,
            "1.4": self._build_tab_1_4,
            "1.5": self._build_tab_1_5,
            "1.6": self._build_tab_1_6,
        }
        sec1_reset = self._build_section_with_menu(self.sec1_frame, sec1_nav, sec1_builders)

        # القسم 2
        self.sec2_frame = tk.Frame(content_area, bg=BG_SUB)
        sec2_nav = [
            ("2.1", "2.1 تلات كلمات للحماية بيتلخبط معناها", "الفرق بين الأوفرلود والشورت سيركت والتيار الزائد"),
            ("2.2", "2.2 مشكلة تيار البدء", "تأثير تيار البدء على الحماية الحرارية والمغناطيسية"),
            ("2.3", "2.3 أنواع قواطع المواتير", "الأنواع الثلاثة لقواطع حماية المواتير"),
            ("2.4", "2.4 دائرة القوى في كل نوع", "مكونات الدائرة لكل من Inverse Time و MCP و MPCB"),
            ("2.5", "2.5 اختيار قاطع Inverse Time Breaker", "نسبة 250% + حاسبة الاختيار + صورة جدول NEC 430.52"),
            ("2.6", "2.6 اختيار قاطع MCP", "نسبة 125% وضبط Ii على 800% + حاسبة + جدول شنايدر"),
            ("2.7", "2.7 اختيار قاطع MPCB", "نسبة 125% أو 100% Rated من الأكبر + حاسبة تفاعلية"),
            ("2.8", "2.8 لو قدرة الموتور بالحصان مش معروفة (LRA)", "اختيار القاطع فوق تيار الدوار المقفل + حاسبة تفاعلية"),
            ("2.9", "2.9 حساب بريكر موتور واحد (تطبيق عملي - مثال 2)", "مقارنة وحساب Inverse Time و MCP و MPCB معاً من FLA"),
            ("2.10", "2.10 ضبط الـ MCP على المنحنى", "قواعد ضبط الـ MCP حسب نوع الموتور (Design B EE / Class B)"),
            ("2.11", "2.11 بريكر الكابل المغذي لمجموعة مواتير", "حساب حماية الكابل لمجموعة مواتير (NEC 430.62)"),
        ]
        sec2_builders = {
            "2.1": self._build_tab_2_1,
            "2.2": self._build_tab_2_2,
            "2.3": self._build_tab_2_3,
            "2.4": self._build_tab_2_4,
            "2.5": self._build_tab_2_5,
            "2.6": self._build_tab_2_6,
            "2.7": self._build_tab_2_7,
            "2.8": self._build_tab_2_8,
            "2.9": self._build_tab_2_9,
            "2.10": self._build_tab_2_10,
            "2.11": self._build_tab_2_11,
        }
        sec2_reset = self._build_section_with_menu(self.sec2_frame, sec2_nav, sec2_builders)

        self.main_sections = {
            "1": (self.sec1_frame, sec1_reset),
            "2": (self.sec2_frame, sec2_reset),
        }
        self.main_btns = {}

        def select_main_section(key):
            for frm, _ in self.main_sections.values():
                frm.pack_forget()
            target_frm, reset_fn = self.main_sections[key]
            reset_fn()
            target_frm.pack(fill="both", expand=True)

            for k, btn in self.main_btns.items():
                if k == key:
                    btn.config(bg=ACCENT, fg="#0F172A", font=("Segoe UI", 11, "bold"))
                else:
                    btn.config(bg=BG_CARD, fg=TXT, font=("Segoe UI", 11))

        for key, label in [
            ("1", "1. تيار الحمل الكامل للموتور"),
            ("2", "2. بريكر حماية الموتور"),
        ]:
            b = tk.Button(
                main_sidebar, text=label,
                command=lambda k=key: select_main_section(k),
                bg=BG_CARD, fg=TXT, anchor="e", justify="right",
                font=("Segoe UI", 11), relief="flat",
                padx=14, pady=14, cursor="hand2",
                activebackground=ACCENT, activeforeground="#0F172A"
            )
            b.pack(fill="x", padx=10, pady=5)
            self.main_btns[key] = b

        select_main_section("1")

    # ==========================================================
    # القسم 1: تيار الحمل الكامل للموتور
    # ==========================================================
    def _build_tab_1_1(self, parent):
        self._make_clean_card(
            parent,
            title="1.1 القدرة المكتوبة على اللوحة",
            lines=[
                "• قدرة الموتور بتتكتب على اللوحة بالحصان، وفي بعض البلاد الأوروبية بالكيلووات.",
                "• وهي في الحالتين قدرة خرج.",
                "• وده بيختلف عن كل المعدات الكهربائية التانية اللي بتتكتب قدرتها بالوات أو بالفولت أمبير، لأن دي قدرة دخل."
            ],
            title_color=TEAL
        )
        self._make_clean_card(
            parent,
            title="النتيجة المترتبة على الفرق ده",
            lines=[
                "• وأول حاجة بتترتب على الفرق ده إن التحويل المعروف هو تحويل بين قدرتي خرج.",
                "• وعشان كده الصح إنه يتكتب على صورته، ومينفعش لوحده إننا نطلع منه تيار الدخل."
            ],
            equation="1 HP (Output)  =  746 W (Output)",
            title_color=AMBER
        )

        tool = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        tool.pack(fill="x", padx=24, pady=10)
        tk.Label(
            tool, text="أداة سريعة: محوّل قدرة الخرج",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        row = tk.Frame(tool, bg=BG_CARD)
        row.pack(fill="x")

        self.conv_val = tk.StringVar(value="10")
        self.conv_unit = tk.StringVar(value="HP")
        self.conv_res = tk.Label(row, text="--", font=("Segoe UI", 12, "bold"), fg=GREEN, bg=BG_CARD)

        tk.Label(row, text="القيمة:", fg=TXT, bg=BG_CARD, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(6, 4))
        ttk.Entry(row, textvariable=self.conv_val, width=10, justify="center", style="Dark.TEntry").pack(side="right", padx=4)
        ttk.Combobox(row, textvariable=self.conv_unit, values=["HP", "kW"], state="readonly", width=6, style="Dark.TCombobox").pack(side="right", padx=6)
        self.conv_res.pack(side="left", padx=8)

        def update_conv(*_):
            try:
                v = float(self.conv_val.get())
                if v <= 0:
                    raise ValueError
                if self.conv_unit.get() == "HP":
                    w = v * 746.0
                    kw = w / 1000.0
                    self.conv_res.config(text=f"Output:  {kw:.2f} kW  |  {w:,.0f} W", fg=GREEN)
                else:
                    w = v * 1000.0
                    hp = w / 746.0
                    self.conv_res.config(text=f"Output:  {hp:.2f} HP  |  {w:,.0f} W", fg=GREEN)
            except ValueError:
                self.conv_res.config(text="أدخل رقماً موجباً صحيحاً", fg=ROSE)

        self.conv_val.trace_add("write", update_conv)
        self.conv_unit.trace_add("write", update_conv)
        update_conv()

    def _build_tab_1_2(self, parent):
        self._make_clean_card(
            parent,
            title="1.2 تيار النيم بليت",
            lines=[
                "• وتيار النيم بليت محسوب على معامل قدرة والكفاءة خاصين بالموتور ده ومن تصنيع الشركة دي.",
                "• يعني لو الموتور اتغير بواحد تاني من شركة تانية، معامل القدرة والكفاءة بيتغيروا.",
                "• والتيار المكتوب بيتغير معاهم، والحسابات اللي كانت مبنية على التيار الأول مش هتحقق الحماية المطلوبة للموتور الجديد.",
                "• وده لوحده سبب كافي إننا نسيب تيار النيم بليت على جنب وقت اختيار البريكر والكابل."
            ],
            title_color=TEAL
        )

    def _build_tab_1_3(self, parent):
        self._make_clean_card(
            parent,
            title="1.3 الحساب الصح بيبدأ من قدرة الدخل",
            lines=[
                "• الحساب الصح بيبدأ من قدرة الدخل.",
                "• لأنها بتساوي قدرة الخرج زائد الفقد، والفقد بيتحكم فيه معامل القدرة والكفاءة."
            ],
            equation="P_input  =  P_output  +  Losses",
            title_color=TEAL
        )

        ex1 = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=12)
        ex1.pack(fill="x", padx=24, pady=6)

        hdr_row = tk.Frame(ex1, bg=BG_CARD)
        hdr_row.pack(fill="x", pady=(0, 6))
        tk.Label(
            hdr_row, text="مثال 1: موتور 50 حصان على 460 فولت (3-Phase)، معامل قدرة 0.85 وكفاءة 0.85",
            font=("Segoe UI", 11, "bold"), fg=ROSE, bg=BG_CARD, anchor="e"
        ).pack(side="right")

        def load_ex1():
            self.c_hp.set("50")
            self.c_v.set("460")
            self.c_pf.set("0.85")
            self.c_eff.set("0.85")

        tk.Button(
            hdr_row, text="طبّق أرقام مثال 1", command=load_ex1,
            bg=ACCENT, fg="#0F172A", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=3, cursor="hand2"
        ).pack(side="left")

        tk.Frame(ex1, bg=BORDER, height=1).pack(fill="x", pady=(0, 8))
        tk.Label(
            ex1, text="• والفرق بين الرقمين هو الفرق بين حماية سليمة وحماية ناقصة.",
            font=("Segoe UI", 10, "bold"), fg=AMBER, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 2))

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=12)
        calc.pack(fill="x", padx=24, pady=6)
        tk.Label(
            calc, text="حاسبة تفاعلية (3-Phase): مقارنة الحساب الصح مع الغلط",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        grid = tk.Frame(calc, bg=BG_CARD)
        grid.pack(fill="x")

        self.c_hp  = tk.StringVar(value="50")
        self.c_v   = tk.StringVar(value="460")
        self.c_pf  = tk.StringVar(value="0.85")
        self.c_eff = tk.StringVar(value="0.85")

        for lbl, var in [
            ("القدرة (HP)", self.c_hp),
            ("الجهد (V)", self.c_v),
            ("معامل القدرة (PF)", self.c_pf),
            ("الكفاءة (Eff)", self.c_eff),
        ]:
            f = tk.Frame(grid, bg=BG_CARD)
            f.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(f, text=lbl, fg=MUTED, bg=BG_CARD, font=("Segoe UI", 9, "bold")).pack(anchor="e")
            ttk.Entry(f, textvariable=var, width=10, justify="center", style="Dark.TEntry").pack(fill="x", pady=(2, 0))

        res_row = tk.Frame(parent, bg=BG_SUB)
        res_row.pack(fill="x", padx=24, pady=6)

        def make_res_card(title, color):
            f = tk.Frame(res_row, bg=BG_CARD, bd=1, relief="solid", padx=12, pady=10)
            f.pack(side="right", expand=True, fill="x", padx=4)
            tk.Label(f, text=title, font=("Segoe UI", 10, "bold"), fg=MUTED, bg=BG_CARD).pack()
            lbl = tk.Label(f, text="--", font=("Consolas", 16, "bold"), fg=color, bg=BG_CARD)
            lbl.pack(pady=(4, 0))
            return lbl

        lbl_ok   = make_res_card("التيار مع الكفاءة (الصح)", GREEN)
        lbl_bad  = make_res_card("التيار بدون الكفاءة (الغلط)", ROSE)
        lbl_diff = make_res_card("الفرق بين الرقمين", AMBER)

        eq_card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=10)
        eq_card.pack(fill="x", padx=24, pady=6)
        tk.Label(
            eq_card, text="المعادلات المستخدمة في الحساب",
            font=("Segoe UI", 11, "bold"), fg=TEAL, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 6))

        eq_ok_box = tk.Frame(eq_card, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=8)
        eq_ok_box.pack(fill="x", pady=4)
        lbl_eq_ok = tk.Label(eq_ok_box, text="--", font=("Consolas", 10, "bold"), fg=GREEN, bg=BG_EQ)
        lbl_eq_ok.pack()

        eq_bad_box = tk.Frame(eq_card, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=8)
        eq_bad_box.pack(fill="x", pady=4)
        lbl_eq_bad = tk.Label(eq_bad_box, text="--", font=("Consolas", 10, "bold"), fg=ROSE, bg=BG_EQ)
        lbl_eq_bad.pack()

        def update_calc(*_):
            try:
                hp  = float(self.c_hp.get())
                v   = float(self.c_v.get())
                pf  = float(self.c_pf.get())
                eff = float(self.c_eff.get())
                if hp <= 0 or v <= 0 or not (0 < pf <= 1) or not (0 < eff <= 1):
                    raise ValueError
                p_out = hp * 746.0
                i_bad = p_out / (math.sqrt(3) * v * pf)
                i_ok  = p_out / (math.sqrt(3) * v * pf * eff)
                diff  = i_ok - i_bad
                lbl_ok.config(text=f"{i_ok:.2f} A", fg=GREEN)
                lbl_bad.config(text=f"{i_bad:.2f} A", fg=ROSE)
                lbl_diff.config(text=f"+{diff:.2f} A", fg=AMBER)

                lbl_eq_ok.config(
                    text=f"I_FL (Correct) = ({hp:g} × 746) / (√3 × {v:g} × {pf:g} × {eff:g}) = {i_ok:.2f} A",
                    fg=GREEN
                )
                lbl_eq_bad.config(
                    text=f"I_FL (Wrong)   = ({hp:g} × 746) / (√3 × {v:g} × {pf:g}) = {i_bad:.2f} A",
                    fg=ROSE
                )
            except ValueError:
                lbl_ok.config(text="--", fg=ROSE)
                lbl_bad.config(text="--", fg=ROSE)
                lbl_diff.config(text="--", fg=ROSE)
                lbl_eq_ok.config(text="تحقق من القيم: HP>0, V>0, 0<PF<=1, 0<Eff<=1", fg=ROSE)
                lbl_eq_bad.config(text="--", fg=MUTED)

        for var in (self.c_hp, self.c_v, self.c_pf, self.c_eff):
            var.trace_add("write", update_calc)
        update_calc()

    def _build_tab_1_4(self, parent):
        self._make_clean_card(
            parent,
            title="1.4 جداول NEC لتيار الحمل الكامل",
            lines=[
                "• وعشان كده عمل الكود الأمريكي جداول بتدي تيار الحمل الكامل متجمّع من بيانات المصنّعين.",
                "• الجداول دي هي المرجع في اختيار البريكر والكابل، وهي المثبتة تحت زي ما هي.",
                "• للاطمئنان: جدول 430.250 عند 50 حصان و460 فولت بيدي 65 أمبير (قريب جداً من 64.8 أمبير بالحساب)."
            ],
            title_color=TEAL
        )

        btn_bar = tk.Frame(parent, bg=BG_SUB)
        btn_bar.pack(fill="x", padx=24, pady=6)

        lbl_info = tk.Label(
            parent, text="", font=("Segoe UI", 10, "bold"),
            fg=AMBER, bg=BG_SUB, anchor="e"
        )
        lbl_info.pack(fill="x", padx=26, pady=(0, 4))

        viewer = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid")
        viewer.pack(fill="both", expand=True, padx=24, pady=(0, 10))

        v_scroll = tk.Scrollbar(viewer, orient="vertical")
        h_scroll = tk.Scrollbar(viewer, orient="horizontal")
        canvas = tk.Canvas(
            viewer, bg=BG_CARD, highlightthickness=0,
            yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set
        )
        v_scroll.config(command=canvas.yview)
        h_scroll.config(command=canvas.xview)

        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        canvas.pack(side="left", fill="both", expand=True)

        img_lbl = tk.Label(canvas, bg=BG_CARD, fg=MUTED, font=("Segoe UI", 11))
        canvas.create_window((0, 0), window=img_lbl, anchor="nw")

        tables = [
            ("430_250", "Table 430.250", "للمواتير ثلاثية الأوجه (3-Phase AC Motors)"),
            ("430_249", "Table 430.249", "للمواتير ثنائية الأوجه (2-Phase AC Motors)"),
            ("430_248", "Table 430.248", "للمواتير أحادية الوجه (1-Phase AC Motors)"),
        ]

        def show_table(key, title, desc):
            self._current_table_key = (key, title, desc)
            lbl_info.config(text=f"{title} — {desc}")
            path = self._find_table_image(key)
            if not path:
                img_lbl.config(
                    image="",
                    text=f"\n\nلم يتم إضافة صورة {title} بعد.\nاضغط على زر \"+ اختر صورة لهذا الجدول\" بالأعلى ليقوم البرنامج بحفظها وعرضها تلقائياً."
                )
                canvas.update_idletasks()
                canvas.config(scrollregion=canvas.bbox("all"))
                return

            tk_img, err = self._load_tk_image(path, max_w=880)
            if err:
                img_lbl.config(image="", text=f"\n\n{err}")
                canvas.update_idletasks()
                canvas.config(scrollregion=canvas.bbox("all"))
                return

            self._img_refs["viewer_1_4"] = tk_img
            img_lbl.config(image=tk_img, text="")
            canvas.update_idletasks()
            canvas.config(scrollregion=canvas.bbox("all"))

        def pick_and_save_image():
            if not self._current_table_key:
                return
            key, title, desc = self._current_table_key
            if self._save_table_image(key, title):
                show_table(key, title, desc)

        tk.Button(
            btn_bar, text="  + اختر صورة لهذا الجدول  ",
            command=pick_and_save_image,
            bg=GREEN, fg="#0F172A", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=12, pady=6, cursor="hand2"
        ).pack(side="left", padx=5)

        for key, title, desc in tables:
            tk.Button(
                btn_bar, text=f"  {title}  ",
                command=lambda k=key, t=title, d=desc: show_table(k, t, d),
                bg=ACCENT, fg="#0F172A", font=("Segoe UI", 10, "bold"),
                relief="flat", padx=12, pady=6, cursor="hand2"
            ).pack(side="right", padx=5)

        show_table(*tables[0])

    def _build_tab_1_5(self, parent):
        self._make_clean_card(
            parent,
            title="القاعدة العامة لتيار النيم بليت",
            lines=[
                "• وتيار النيم بليت ليه مكان واحد بس بيتستخدم فيه، وهو خمس حالات:"
            ],
            title_color=TEAL
        )
        self._make_clean_card(
            parent,
            title="الحالات الخمسة لاستخدام تيار النيم بليت",
            lines=[
                "1. لو سرعة الموتور أقل من 1200 لفة في الدقيقة، لأن تيار الحمل الكامل في الحالة دي بيبقى عالي جداً.",
                "2. المواتير متعددة السرعات، لأن تيار الحمل الكامل بيتغير بتغير السرعة.",
                "3. المواتير اللي بتُبدأ بمحول تردد متغير، ولو ملقيتش التيار على النيم بليت بتضرب قيم الجداول في 1.5.",
                "4. مواتير تشغيل المحابس.",
                "5. مواتير العزم."
            ],
            equation="Multispeed  |  VFD (Table × 1.5)  |  Valve Actuated  |  Torque Motors  |  < 1200 RPM",
            title_color=AMBER
        )

        tool = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        tool.pack(fill="x", padx=24, pady=10)
        tk.Label(
            tool, text="حاسبة قاعدة الـ VFD (في حالة عدم وجود تيار النيم بليت)",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        row = tk.Frame(tool, bg=BG_CARD)
        row.pack(fill="x", pady=4)

        vfd_table_i = tk.StringVar(value="65")
        vfd_res = tk.Label(row, text="--", font=("Segoe UI", 12, "bold"), fg=GREEN, bg=BG_CARD)

        tk.Label(row, text="تيار الجدول (أمبير):", fg=TXT, bg=BG_CARD, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(6, 4))
        ttk.Entry(row, textvariable=vfd_table_i, width=12, justify="center", style="Dark.TEntry").pack(side="right", padx=6)
        vfd_res.pack(side="left", padx=8)

        eq_box = tk.Frame(tool, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=8)
        eq_box.pack(fill="x", pady=(10, 2))
        vfd_eq = tk.Label(eq_box, text="--", font=("Consolas", 11, "bold"), fg=AMBER, bg=BG_EQ)
        vfd_eq.pack()

        def update_vfd(*_):
            try:
                itbl = float(vfd_table_i.get())
                if itbl <= 0:
                    raise ValueError
                ivfd = itbl * 1.5
                vfd_res.config(text=f"VFD Current = {ivfd:.2f} A", fg=GREEN)
                vfd_eq.config(text=f"I_VFD  =  Table_Current × 1.5  =  {itbl:g} × 1.5  =  {ivfd:.2f} A", fg=AMBER)
            except ValueError:
                vfd_res.config(text="أدخل رقماً موجباً صحيحاً", fg=ROSE)
                vfd_eq.config(text="--", fg=MUTED)

        vfd_table_i.trace_add("write", update_vfd)
        update_vfd()

    def _build_tab_1_6(self, parent):
        self._make_clean_card(
            parent,
            title="الغلط اللي بيتكرر في الحساب",
            lines=[
                "• الغلط اللي بيتكرر إن الواحد ياخد القدرة بالحصان ويضربها في 746 ويبدأ يحسب على طول.",
                "• وبينسى إن قدرة الدخل بتساوي قدرة الخرج مقسومة على الكفاءة."
            ],
            equation="P_input  =  P_output  ÷  Efficiency",
            title_color=ROSE
        )
        self._make_clean_card(
            parent,
            title="الترتيب الصحيح والقاعدة العملية",
            lines=[
                "1. اضرب القدرة بالحصان في 746 الأول.",
                "2. اقسم الناتج على الكفاءة.",
                "3. بعدين طلّع التيار.",
                "• القاعدة العملية: احسب بالكفاءة ومعامل القدرة، أو خد القيمة من الجداول على طول.",
                "• وماتستخدمش تيار النيم بليت في اختيار البريكر أو الكابل."
            ],
            title_color=TEAL
        )

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=12)
        calc.pack(fill="x", padx=24, pady=6)
        tk.Label(
            calc, text="حاسبة الخطوات الصحيحة بالترتيب (3-Phase — 3 خطوات)",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        grid = tk.Frame(calc, bg=BG_CARD)
        grid.pack(fill="x")

        s_hp  = tk.StringVar(value="50")
        s_v   = tk.StringVar(value="460")
        s_pf  = tk.StringVar(value="0.85")
        s_eff = tk.StringVar(value="0.85")

        for lbl, var in [
            ("القدرة (HP)", s_hp),
            ("الجهد (V)", s_v),
            ("معامل القدرة (PF)", s_pf),
            ("الكفاءة (Eff)", s_eff),
        ]:
            f = tk.Frame(grid, bg=BG_CARD)
            f.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(f, text=lbl, fg=MUTED, bg=BG_CARD, font=("Segoe UI", 9, "bold")).pack(anchor="e")
            ttk.Entry(f, textvariable=var, width=10, justify="center", style="Dark.TEntry").pack(fill="x", pady=(2, 0))

        steps_row = tk.Frame(parent, bg=BG_SUB)
        steps_row.pack(fill="x", padx=24, pady=8)

        def make_step_card(title, color):
            f = tk.Frame(steps_row, bg=BG_CARD, bd=1, relief="solid", padx=12, pady=10)
            f.pack(side="right", expand=True, fill="x", padx=4)
            tk.Label(f, text=title, font=("Segoe UI", 10, "bold"), fg=MUTED, bg=BG_CARD).pack()
            lbl_val = tk.Label(f, text="--", font=("Consolas", 14, "bold"), fg=color, bg=BG_CARD)
            lbl_val.pack(pady=(4, 2))
            lbl_eq = tk.Label(f, text="--", font=("Consolas", 9), fg=TXT, bg=BG_CARD)
            lbl_eq.pack()
            return lbl_val, lbl_eq

        v1, e1 = make_step_card("1. قدرة الخرج (وات)", AMBER)
        v2, e2 = make_step_card("2. قدرة الدخل (وات)", TEAL)
        v3, e3 = make_step_card("3. تيار الحمل الكامل", GREEN)

        def update_steps(*_):
            try:
                hp  = float(s_hp.get())
                v   = float(s_v.get())
                pf  = float(s_pf.get())
                eff = float(s_eff.get())
                if hp <= 0 or v <= 0 or not (0 < pf <= 1) or not (0 < eff <= 1):
                    raise ValueError
                p_out = hp * 746.0
                p_in  = p_out / eff
                i_fl  = p_in / (math.sqrt(3) * v * pf)

                v1.config(text=f"{p_out:,.0f} W", fg=AMBER)
                e1.config(text=f"{hp:g} × 746")
                v2.config(text=f"{p_in:,.0f} W", fg=TEAL)
                e2.config(text=f"{p_out:,.0f} ÷ {eff:g}")
                v3.config(text=f"{i_fl:.2f} A", fg=GREEN)
                e3.config(text=f"{p_in:,.0f} ÷ (√3 × {v:g} × {pf:g})")
            except ValueError:
                for val_lbl, eq_lbl in ((v1, e1), (v2, e2), (v3, e3)):
                    val_lbl.config(text="--", fg=ROSE)
                    eq_lbl.config(text="تحقق من القيم")

        for var in (s_hp, s_v, s_pf, s_eff):
            var.trace_add("write", update_steps)
        update_steps()

    # ==========================================================
    # القسم 2: بريكر حماية الموتور
    # ==========================================================
    def _build_tab_2_1(self, parent):
        self._make_clean_card(
            parent,
            title="مقدمة",
            lines=["• الحماية في الدائرة تلات كلمات بتتستخدم كتير، وكل واحدة ليها معنى مختلف."],
            title_color=ACCENT
        )
        self._make_clean_card(
            parent,
            title="1. حماية الأوفرلود",
            lines=[
                "• حماية الدائرة من زيادة التيار المار فيها عن التيار المقنن بسبب زيادة التحميل.",
                "• زي ما توصل أجهزة كتير على دائرة برايز واحدة.",
                "• بتتم بعنصر حراري ثنائي المعدن بيتلوي بالحرارة فيفتح القاطع بعد وقت تأخير.",
                "• العلاقة بين التيار والزمن عكسية: كل ما التيار يكبر الزمن يقل."
            ],
            equation="Overload Protection  |  Thermal Protection (Bimetal Element)  |  Inverse Time Delay",
            title_color=AMBER
        )
        self._make_clean_card(
            parent,
            title="2. حماية الشورت سيركت",
            lines=["• بتتم بمغناطيس كهربائي بيشد ذراع فيفتح القاطع على طول من غير وقت تأخير."],
            equation="Short Circuit Protection  |  Magnetic Protection  |  Instantaneous",
            title_color=ROSE
        )
        self._make_clean_card(
            parent,
            title="3. حماية التيار الزائد",
            lines=["• وهي بتجمع الأولى والتانية مع بعض."],
            equation="Overcurrent Protection  |  Thermal Magnetic Protection",
            title_color=GREEN
        )

    def _build_tab_2_2(self, parent):
        self._make_clean_card(
            parent,
            title="مشكلة تيار البدء في الموتور",
            lines=[
                "• مشكلة الموتور بالتحديد إن تيار البدء بيمر فيه بأضعاف التيار المقنن لكم ثانية.",
                "• والحماية الحرارية مش بتتأثر بالتيار ده لأنها بتشتغل بزمن تأخير أطول منه.",
                "• أما الحماية المغناطيسية فورية، وعشان كده لازم تتضبط على قيمة أعلى من تيار البدء عشان تسمح بمروره.",
                "• ومن القيد ده اتولد تقسيم قواطع المواتير."
            ],
            equation="Inrush Current (Starting Current)  >>  Thermal: Delay  |  Magnetic: Instantaneous",
            title_color=AMBER
        )

    def _build_tab_2_3(self, parent):
        self._make_clean_card(
            parent,
            title="مقدمة",
            lines=["• وقواطع المواتير تلات أنواع رئيسية:"],
            title_color=ACCENT
        )
        self._make_clean_card(
            parent,
            title="1. قاطع الحماية ذو الزمن العكسي",
            lines=[
                "• قاطع عادي فيه حماية حرارية ومغناطيسية.",
                "• وبيبقى قابل للضبط أو غير قابل للضبط."
            ],
            equation="Inverse Time Breaker  |  MCCB (Thermal-Magnetic)  |  Adjustable / Non-Adjustable",
            title_color=TEAL
        )
        self._make_clean_card(
            parent,
            title="2. قاطع الفصل اللحظي",
            lines=[
                "• نوع خاص من القواطع فيه حماية مغناطيسية بس.",
                "• وغالباً بيكون قابل للضبط."
            ],
            equation="Instantaneous Trip Breaker  |  MCP (Motor-Circuit Protector)  |  Motor Application CB",
            title_color=AMBER
        )
        self._make_clean_card(
            parent,
            title="3. قاطع حماية الموتور المتكامل",
            lines=[
                "• نوع خاص لحماية المواتير بس.",
                "• بيجمع الحماية المغناطيسية مع أوفرلود ريلاي مدمج."
            ],
            equation="MPCB (Motor Protection Circuit Breaker)  |  Manual Motor Controller Type-E  |  GV3",
            title_color=GREEN
        )

    def _build_tab_2_4(self, parent):
        self._make_clean_card(
            parent,
            title="مقدمة",
            lines=["• ودائرة القوى بتختلف على حسب نوع قاطع الحماية المستخدم:"],
            title_color=ACCENT
        )
        self._make_clean_card(
            parent,
            title="1. مع قاطع الزمن العكسي",
            lines=["• بتتكون من قاطع الحماية وكونتاكتور وأوفرلود ريلاي."],
            equation="Inverse Time Breaker  +  Contactor  +  Overload Relay",
            title_color=TEAL
        )
        self._make_clean_card(
            parent,
            title="2. مع قاطع الفصل اللحظي",
            lines=["• نفس المكونات: قاطع الحماية وكونتاكتور وأوفرلود ريلاي."],
            equation="MCP  +  Contactor  +  Overload Relay",
            title_color=AMBER
        )
        self._make_clean_card(
            parent,
            title="3. مع قاطع حماية الموتور المتكامل",
            lines=[
                "• بتتكون من قاطع الحماية وكونتاكتور بس.",
                "• لأن الأوفرلود مدمج جوه القاطع نفسه."
            ],
            equation="MPCB (Built-in Overload)  +  Contactor",
            title_color=GREEN
        )

    def _build_tab_2_5(self, parent):
        self._make_clean_card(
            parent,
            title="خطوات اختيار قاطع الزمن العكسي",
            lines=[
                "• بيتم الاختيار على أساس تمرير تيار البدء من غير فصل.",
                "1. هات تيار الحمل الكامل من الجداول 430.248 و430.249 و430.250، مش من النيم بليت.",
                "2. اضرب الناتج في 250%.",
                "3. اختار قاطع قياسي يساوي الناتج، ولو ملقيتوش اختار القياسي الأعلى اللي بعده على طول.",
                "• النسب المعتمدة لكل نوع متجمعة في جدول 430.52."
            ],
            equation="I_breaker  =  FLC (Table) × 250%   ->   Next Standard Breaker (>=)",
            title_color=TEAL
        )

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        calc.pack(fill="x", padx=24, pady=8)
        tk.Label(
            calc, text="حاسبة اختيار قاطع Inverse Time Breaker (250%)",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        row = tk.Frame(calc, bg=BG_CARD)
        row.pack(fill="x", pady=4)
        var_flc = tk.StringVar(value="65")
        tk.Label(row, text="تيار الجدول FLC (أمبير):", fg=TXT, bg=BG_CARD, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(6, 4))
        ttk.Entry(row, textvariable=var_flc, width=12, justify="center", style="Dark.TEntry").pack(side="right", padx=6)

        res_lbl = tk.Label(row, text="--", font=("Segoe UI", 12, "bold"), fg=GREEN, bg=BG_CARD)
        res_lbl.pack(side="left", padx=8)

        eq_box = tk.Frame(calc, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=8)
        eq_box.pack(fill="x", pady=(8, 2))
        eq_lbl = tk.Label(eq_box, text="--", font=("Consolas", 11, "bold"), fg=AMBER, bg=BG_EQ)
        eq_lbl.pack()

        def upd(*_):
            try:
                flc = float(var_flc.get())
                if flc <= 0:
                    raise ValueError
                raw = flc * 2.5
                std = next_std_breaker(raw)
                res_lbl.config(text=f"Standard Breaker: {fmt_breaker(std)}", fg=GREEN if std else ROSE)
                eq_lbl.config(text=f"{flc:g} × 2.5 = {raw:.2f} A   ->   Standard = {fmt_breaker(std)}", fg=AMBER if std else ROSE)
            except ValueError:
                res_lbl.config(text="أدخل رقماً موجباً صحيحاً", fg=ROSE)
                eq_lbl.config(text="--", fg=MUTED)

        var_flc.trace_add("write", upd)
        upd()

        self._make_single_image_card(parent, "nec_430_52", "NEC Table 430.52", "النسب المعتمدة لحماية المواتير")

    def _build_tab_2_6(self, parent):
        self._make_clean_card(
            parent,
            title="خطوات اختيار قاطع MCP",
            lines=[
                "• اختيار القاطع بنفس المنطق مع نسبة 125%.",
                "1. هات تيار الحمل الكامل من الجداول.",
                "2. اضربه في 125%، أو استخدم جدول شنايدر لاختيار قواطع حماية المواتير.",
                "3. اختار القاطع القياسي يساوي الناتج أو الأعلى اللي بعده على طول.",
                "4. اضبط قيمة الحماية المغناطيسية اللحظية على 800% من تيار الحمل الكامل أو أعلى قيمة متاحة بعده (وفق NEC 430.52(C)(3))."
            ],
            equation="I_MCP = FLC × 125%  |  Magnetic Pickup (Ii) = FLC × 800%",
            title_color=AMBER
        )

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        calc.pack(fill="x", padx=24, pady=8)
        tk.Label(
            calc, text="حاسبة اختيار قاطع MCP وضبط Ii",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        row = tk.Frame(calc, bg=BG_CARD)
        row.pack(fill="x", pady=4)
        var_flc = tk.StringVar(value="65")
        tk.Label(row, text="تيار الجدول FLC (أمبير):", fg=TXT, bg=BG_CARD, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(6, 4))
        ttk.Entry(row, textvariable=var_flc, width=12, justify="center", style="Dark.TEntry").pack(side="right", padx=6)

        res_row = tk.Frame(calc, bg=BG_CARD)
        res_row.pack(fill="x", pady=(10, 2))

        def make_box(title, color):
            f = tk.Frame(res_row, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=10)
            f.pack(side="right", expand=True, fill="x", padx=4)
            tk.Label(f, text=title, font=("Segoe UI", 10, "bold"), fg=MUTED, bg=BG_EQ).pack()
            lbl = tk.Label(f, text="--", font=("Consolas", 14, "bold"), fg=color, bg=BG_EQ)
            lbl.pack(pady=(4, 0))
            return lbl

        lbl_125 = make_box("125% من التيار", AMBER)
        lbl_std = make_box("القاطع القياسي (>=)", GREEN)
        lbl_ii  = make_box("ضبط المغناطيسي Ii (800%)", ROSE)

        def upd(*_):
            try:
                flc = float(var_flc.get())
                if flc <= 0:
                    raise ValueError
                r125 = flc * 1.25
                std  = next_std_breaker(r125)
                ii   = flc * 8.0
                lbl_125.config(text=f"{r125:.2f} A", fg=AMBER)
                lbl_std.config(text=fmt_breaker(std), fg=GREEN if std else ROSE)
                lbl_ii.config(text=f"{ii:.1f} A", fg=ROSE)
            except ValueError:
                lbl_125.config(text="--", fg=ROSE)
                lbl_std.config(text="--", fg=ROSE)
                lbl_ii.config(text="--", fg=ROSE)

        var_flc.trace_add("write", upd)
        upd()

        self._make_single_image_card(parent, "schneider_2_6", "جدول شنايدر (مرجع MCP)", "لاختيار قواطع حماية المواتير")

    def _build_tab_2_7(self, parent):
        self._make_clean_card(
            parent,
            title="خطوات اختيار قاطع MPCB",
            lines=[
                "1. احسب 125% من تيار الحمل الكامل، أو 125% من تيار النيم بليت، أيهما أكبر.",
                "2. اختار القاطع القياسي يساوي الناتج أو الأعلى اللي بعده على طول.",
                "3. لو القاطع من النوع المصنف 100% بتبقى النسبة 100% من أيهما أكبر بدل 125%."
            ],
            equation="Standard: 125% × Max(FLC, Nameplate)  |  100% Rated: 100% × Max(FLC, Nameplate)",
            title_color=GREEN
        )

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        calc.pack(fill="x", padx=24, pady=8)
        tk.Label(
            calc, text="حاسبة اختيار قاطع MPCB",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        grid = tk.Frame(calc, bg=BG_CARD)
        grid.pack(fill="x")

        v_flc  = tk.StringVar(value="65")
        v_np   = tk.StringVar(value="62")
        v_type = tk.StringVar(value="عادي (125%)")

        for lbl, widget_fn in [
            ("تيار الجدول FLC (أمبير)", lambda p: ttk.Entry(p, textvariable=v_flc, width=12, justify="center", style="Dark.TEntry")),
            ("تيار النيم بليت (أمبير)", lambda p: ttk.Entry(p, textvariable=v_np, width=12, justify="center", style="Dark.TEntry")),
            ("نوع القاطع", lambda p: ttk.Combobox(p, textvariable=v_type, values=["عادي (125%)", "100% Rated"], state="readonly", width=14, style="Dark.TCombobox")),
        ]:
            f = tk.Frame(grid, bg=BG_CARD)
            f.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(f, text=lbl, fg=MUTED, bg=BG_CARD, font=("Segoe UI", 9, "bold")).pack(anchor="e")
            widget_fn(f).pack(fill="x", pady=(2, 0))

        eq_box = tk.Frame(calc, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=10)
        eq_box.pack(fill="x", pady=(12, 2))
        out_lbl = tk.Label(eq_box, text="--", font=("Consolas", 12, "bold"), fg=GREEN, bg=BG_EQ)
        out_lbl.pack()

        def upd(*_):
            try:
                flc = float(v_flc.get())
                np  = float(v_np.get())
                if flc <= 0 or np <= 0:
                    raise ValueError
                mx = max(flc, np)
                factor = 1.0 if v_type.get() == "100% Rated" else 1.25
                req = mx * factor
                std = next_std_breaker(req)
                out_lbl.config(
                    text=f"Max({flc:g}, {np:g}) × {int(factor*100)}% = {req:.2f} A   ->   Standard MPCB = {fmt_breaker(std)}",
                    fg=GREEN if std else ROSE
                )
            except ValueError:
                out_lbl.config(text="أدخل أرقاماً موجبة صحيحة", fg=ROSE)

        for var in (v_flc, v_np, v_type):
            var.trace_add("write", upd)
        upd()

    def _build_tab_2_8(self, parent):
        self._make_clean_card(
            parent,
            title="القاعدة عند عدم معرفة القدرة بالحصان",
            lines=[
                "• لو قدرة الموتور بالحصان مش معروفة، بنستخدم تيار الدوار المقفل.",
                "• بنختار أمبير القاطع على القيمة القياسية الأعلى اللي بعدها على طول فوق تيار الدوار المقفل.",
                "• وده في حالة قواطع الزمن العكسي وقواطع الفصل اللحظي بس."
            ],
            equation="Unknown HP  ->  Use LRA (Locked Rotor Current)  ->  Next Standard > LRA",
            title_color=ROSE
        )

        calc = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        calc.pack(fill="x", padx=24, pady=8)
        tk.Label(
            calc, text="حاسبة اختيار القاطع من تيار LRA",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        row = tk.Frame(calc, bg=BG_CARD)
        row.pack(fill="x", pady=4)
        var_lra = tk.StringVar(value="180")
        tk.Label(row, text="تيار الدوار المقفل LRA (أمبير):", fg=TXT, bg=BG_CARD, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(6, 4))
        ttk.Entry(row, textvariable=var_lra, width=12, justify="center", style="Dark.TEntry").pack(side="right", padx=6)

        res_lbl = tk.Label(row, text="--", font=("Segoe UI", 12, "bold"), fg=GREEN, bg=BG_CARD)
        res_lbl.pack(side="left", padx=8)

        def upd(*_):
            try:
                lra = float(var_lra.get())
                if lra <= 0:
                    raise ValueError
                std = next_std_above(lra)
                res_lbl.config(text=f"Standard Breaker > LRA :  {fmt_breaker(std)}", fg=GREEN if std else ROSE)
            except ValueError:
                res_lbl.config(text="أدخل رقماً موجباً صحيحاً", fg=ROSE)

        var_lra.trace_add("write", upd)
        upd()

    def _build_tab_2_9(self, parent):
        calc_card = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        calc_card.pack(fill="x", padx=24, pady=8)

        tk.Label(
            calc_card, text="2.9 حساب بريكر موتور واحد (تطبيق عملي - مثال 2)",
            font=("Segoe UI", 12, "bold"), bg=BG_CARD, fg=TEAL, anchor="e", justify="right"
        ).pack(fill="x", pady=(0, 5))

        tk.Label(
            calc_card,
            text="أدخل تيار الحمل الكامل (FLA) من جداول NEC (مع افتراض أن تيار النيم بليت ≤ FLA في حالة MPCB):",
            font=("Segoe UI", 10), bg=BG_CARD, fg=MUTED, anchor="e", justify="right"
        ).pack(fill="x", pady=(0, 10))

        input_frame = tk.Frame(calc_card, bg=BG_SUB)
        input_frame.pack(fill="x", pady=5)

        tk.Label(
            input_frame, text="تيار الحمل الكامل (FLA - أمبير):",
            font=("Segoe UI", 10, "bold"), bg=BG_SUB, fg=TXT, anchor="e", justify="right"
        ).pack(side="right", padx=10, pady=10)

        self.fla_var_2_9 = tk.StringVar(value="11.0")
        ttk.Entry(
            input_frame, textvariable=self.fla_var_2_9,
            justify="center", width=12, style="Dark.TEntry"
        ).pack(side="right", padx=10, pady=10)

        eq_frame = tk.Frame(calc_card, bg=BG_EQ, bd=1, relief="solid")
        eq_frame.pack(fill="x", pady=10)

        eq_text = (
            "المعادلات المطبقة (التقريب للأعلى أو المساوي >=):\n"
            "• Inverse Time = FLA × 2.5\n"
            "• MCP = FLA × 1.25  (مع ضبط التثبيت Ii على 800% × FLA)\n"
            "• MPCB = Max(FLA, Nameplate) × 1.25"
        )
        tk.Label(
            eq_frame, text=eq_text, font=("Segoe UI", 10, "bold"),
            bg=BG_EQ, fg=AMBER, anchor="e", justify="right"
        ).pack(fill="x", padx=12, pady=10)

        results_frame = tk.Frame(calc_card, bg=BG_CARD)
        results_frame.pack(fill="x", pady=(5, 10))

        lbl_inv_res = tk.Label(results_frame, text="", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=GREEN, anchor="e", justify="right")
        lbl_inv_res.pack(fill="x", pady=3)

        lbl_mcp_res = tk.Label(results_frame, text="", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=GREEN, anchor="e", justify="right")
        lbl_mcp_res.pack(fill="x", pady=3)

        lbl_mpcb_res = tk.Label(results_frame, text="", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=GREEN, anchor="e", justify="right")
        lbl_mpcb_res.pack(fill="x", pady=3)

        def update_calculations(*_):
            try:
                fla = float(self.fla_var_2_9.get())
                if fla <= 0:
                    raise ValueError

                calc_inv = fla * 2.5
                std_inv = next_std_breaker(calc_inv)

                calc_mcp = fla * 1.25
                std_mcp = next_std_breaker(calc_mcp)
                setting_mcp = fla * 8.0

                calc_mpcb = fla * 1.25
                std_mpcb = next_std_breaker(calc_mpcb)

                lbl_inv_res.config(
                    text=f"• قاطع Inverse Time: {fla:g} × 2.5 = {calc_inv:.2f} A  ←  القياسي: {fmt_breaker(std_inv)}",
                    fg=GREEN if std_inv else ROSE
                )
                lbl_mcp_res.config(
                    text=f"• قاطع MCP: {fla:g} × 1.25 = {calc_mcp:.2f} A  ←  القياسي: {fmt_breaker(std_mcp)}  (ضبط Ii على {setting_mcp:.1f} A أو أعلى)",
                    fg=GREEN if std_mcp else ROSE
                )
                lbl_mpcb_res.config(
                    text=f"• قاطع MPCB: {fla:g} × 1.25 = {calc_mpcb:.2f} A  ←  القياسي: {fmt_breaker(std_mpcb)}",
                    fg=GREEN if std_mpcb else ROSE
                )
            except ValueError:
                lbl_inv_res.config(text="• قاطع Inverse Time: خطأ في إدخال القيم الرقمية!", fg=ROSE)
                lbl_mcp_res.config(text="• قاطع MCP: خطأ في إدخال القيم الرقمية!", fg=ROSE)
                lbl_mpcb_res.config(text="• قاطع MPCB: خطأ في إدخال القيم الرقمية!", fg=ROSE)

        self.fla_var_2_9.trace_add("write", update_calculations)
        update_calculations()

    def _build_tab_2_10(self, parent):
        self._make_clean_card(
            parent,
            title="2.10 ضبط الـ MCP على المنحنى",
            lines=[
                "• في حالة الـ MCP الضبط بيبدأ من 800% (مذكورة في 2.6)، وللمواتير الموفرة للطاقة من 1100% من تيار الحمل الكامل وتُتَّبع الخطوة التالية:",
                "• لو المنحنى بيتقاطع مع تيار البدء يترفع الضبط لـ 1300% لكل المواتير ما عدا مواتير NEMA Design B Energy-Efficient.",
                "• ولمواتير Design B Energy-Efficient (المشار إليها في الكتاب بـ Class B) يترفع لـ 1700%.",
                "• الخطوة الأخيرة استثنائية (NEC 430.52(C)(3) Exception No.1)، وبتستخدم لما الموتور بيدير ماكينات كبيرة محتاجة تيار بدء عالي لفترة طويلة نسبياً."
            ],
            equation="MCP Trip Limit: 800% / 1100% FLC  ->  Other: 1300%  |  Design B (EE): 1700%",
            title_color=TEAL
        )

        tool = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        tool.pack(fill="x", padx=24, pady=10)
        tk.Label(
            tool, text="حاسبة ضبط الـ MCP على المنحنى (حسب الفئة)",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        grid = tk.Frame(tool, bg=BG_CARD)
        grid.pack(fill="x")

        self.mcp_flc = tk.StringVar(value="50")
        self.mcp_cls = tk.StringVar(value="نقطة البداية (1100%)")

        for lbl, widget_fn in [
            ("تيار الحمل الكامل FLC (أمبير)", lambda p: ttk.Entry(p, textvariable=self.mcp_flc, width=12, justify="center", style="Dark.TEntry")),
            ("فئة الموتور / مرحلة الضبط", lambda p: ttk.Combobox(
                p, textvariable=self.mcp_cls,
                values=[
                    "نقطة البداية (1100%)",
                    "عادي - غير موفّر للطاقة (1300%)",
                    "Design B EE / Class B (1700%)",
                ],
                state="readonly", width=26, style="Dark.TCombobox"
            )),
        ]:
            f = tk.Frame(grid, bg=BG_CARD)
            f.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(f, text=lbl, fg=MUTED, bg=BG_CARD, font=("Segoe UI", 9, "bold")).pack(anchor="e")
            widget_fn(f).pack(fill="x", pady=(2, 0))

        eq_box = tk.Frame(tool, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=10)
        eq_box.pack(fill="x", pady=(12, 2))
        self.mcp_res_lbl = tk.Label(eq_box, text="--", font=("Consolas", 12, "bold"), fg=GREEN, bg=BG_EQ)
        self.mcp_res_lbl.pack()

        def update_mcp(*_):
            try:
                flc = float(self.mcp_flc.get())
                cls_val = self.mcp_cls.get()
                if flc <= 0:
                    raise ValueError
                if "1700%" in cls_val:
                    pct = 17.0
                    txt_desc = "Design B EE / Class B (1700%)"
                elif "1300%" in cls_val:
                    pct = 13.0
                    txt_desc = "Other Motors (1300%)"
                else:
                    pct = 11.0
                    txt_desc = "Start (1100%)"

                res = flc * pct
                self.mcp_res_lbl.config(
                    text=f"MCP Magnetic Trip (Ii) = {flc:g} × {int(pct*100)}% = {res:.2f} A  [{txt_desc}]",
                    fg=GREEN
                )
            except ValueError:
                self.mcp_res_lbl.config(text="أدخل رقماً موجباً صحيحاً", fg=ROSE)

        self.mcp_flc.trace_add("write", update_mcp)
        self.mcp_cls.trace_add("write", update_mcp)
        update_mcp()

    def _build_tab_2_11(self, parent):
        self._make_clean_card(
            parent,
            title="2.11 بريكر الكابل المغذي لمجموعة مواتير",
            lines=[
                "• بريكر الحماية للكابل اللي بيغذي مجموعة مواتير بيكون من النوع Inverse Time Breaker، وبيتحسب طبقاً لـ NEC 430.62(A):",
                "1. احسب القاطع القياسي لحماية أكبر موتور (FLC × 250% ثم القيمة القياسية >=)، ولو فيه أكتر من موتور بنفس القدرة الكبرى بيتحسب واحد منهم ويتضم الباقي للمجموع.",
                "2. اجمع تيارات الحمل الكامل لباقي المواتير من الجداول.",
                "3. أقصى قيمة لحماية الكابل = القاطع القياسي لأكبر موتور + مجموع تيارات الباقي.",
                "4. اختار استاندرد بريكر يساوي الناتج، ولو ملقيتوش اختار الاستاندرد الأقل اللي قبله على طول، مش الأعلى."
            ],
            equation="Feeder Max = Std_Breaker(Largest FLC × 250%) + Sum(Other FLCs)  ->  Standard (<= Result)",
            title_color=TEAL
        )

        tool = tk.Frame(parent, bg=BG_CARD, bd=1, relief="solid", padx=18, pady=14)
        tool.pack(fill="x", padx=24, pady=10)
        tk.Label(
            tool, text="حاسبة بريكر الكابل لمجموعة مواتير (NEC 430.62(A))",
            font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=BG_CARD, anchor="e"
        ).pack(fill="x", pady=(0, 8))

        grid = tk.Frame(tool, bg=BG_CARD)
        grid.pack(fill="x")

        self.grp_max_flc = tk.StringVar(value="65")
        self.grp_sum_rest = tk.StringVar(value="40")

        for lbl, var in [
            ("تيار الجدول لأكبر موتور FLC (أمبير)", self.grp_max_flc),
            ("مجموع تيارات باقي المواتير (أمبير)", self.grp_sum_rest),
        ]:
            f = tk.Frame(grid, bg=BG_CARD)
            f.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(f, text=lbl, fg=MUTED, bg=BG_CARD, font=("Segoe UI", 9, "bold")).pack(anchor="e")
            ttk.Entry(f, textvariable=var, width=12, justify="center", style="Dark.TEntry").pack(fill="x", pady=(2, 0))

        eq_box = tk.Frame(tool, bg=BG_EQ, bd=1, relief="solid", padx=12, pady=10)
        eq_box.pack(fill="x", pady=(12, 2))
        self.grp_res_lbl = tk.Label(
            eq_box, text="--", font=("Segoe UI", 11, "bold"),
            fg=GREEN, bg=BG_EQ, justify="right", anchor="e"
        )
        self.grp_res_lbl.pack(fill="x")

        def update_grp(*_):
            try:
                m_flc = float(self.grp_max_flc.get())
                rest  = float(self.grp_sum_rest.get())
                if m_flc <= 0 or rest < 0:
                    raise ValueError
                prot_max_raw = m_flc * 2.5
                prot_max_std = next_std_breaker(prot_max_raw)
                if prot_max_std is None:
                    self.grp_res_lbl.config(
                        text=f"حماية أكبر موتور (250%) = {prot_max_raw:.2f} A — تجاوز أكبر قاطع قياسي (6000 A)",
                        fg=ROSE
                    )
                    return

                total_req = prot_max_std + rest
                std_below = next_std_below_or_equal(total_req)
                feeder_txt = fmt_breaker(std_below, fallback="أقل من أصغر قاطع قياسي (15 A)")

                self.grp_res_lbl.config(
                    text=(
                        f"• حماية أكبر موتور: {m_flc:g} × 2.5 = {prot_max_raw:.2f} A  ←  القاطع القياسي: {prot_max_std} A\n"
                        f"• أقصى قيمة للمغذي: {prot_max_std} + {rest:g} = {total_req:.2f} A  ←  البريكر القياسي (<=): {feeder_txt}"
                    ),
                    fg=GREEN if std_below is not None else ROSE
                )
            except ValueError:
                self.grp_res_lbl.config(text="أدخل أرقاماً صحيحة (FLC > 0 وباقي المواتير >= 0)", fg=ROSE)

        self.grp_max_flc.trace_add("write", update_grp)
        self.grp_sum_rest.trace_add("write", update_grp)
        update_grp()


if __name__ == "__main__":
    app = MotorCh1App()
    app.mainloop()
```
