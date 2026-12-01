import os

import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch
from PIL import Image, ImageDraw

# دعم الحروف العربية داخل الرسوم (اختياري: pip install arabic-reshaper python-bidi)
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_AR = True
except ImportError:
    HAS_AR = False

st.set_page_config(
    page_title="الأعداد المركبة",
    page_icon="🔢",
    layout="wide"
)

# ==================================================
# التصميم العام
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');

html, body, [class*="css"], [data-testid="stApp"] {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    background:
        radial-gradient(circle at 15% 0%, #2d1b7a 0%, transparent 45%),
        radial-gradient(circle at 90% 10%, #1d2f8f 0%, transparent 40%),
        linear-gradient(180deg, #0a0f3f, #060a28);
    color: #f5f3ff;
}

header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 1.5rem !important;
    max-width: 1500px;
}

h1, h2, h3, p, label, span { font-family: 'Cairo', sans-serif !important; }

[data-testid="stWidgetLabel"] p { color: #e9d5ff !important; font-weight: 700; }
div[data-testid="stRadio"] { direction: rtl; }
div[data-testid="stRadio"] label p { color: #f5f3ff !important; }

/* ---------- الترويسة ---------- */
.top-header {
    display: flex;
    direction: ltr;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}
.th-side { width: 270px; display: flex; }
.th-side.right { justify-content: flex-end; }
.i-logo {
    font-family: Georgia, 'Times New Roman', serif !important;
    font-style: italic;
    font-size: 78px;
    line-height: 1;
    color: #d8a8ff;
    text-shadow: 0 0 22px #a855f7, 0 0 40px #7c3aed;
    padding-left: 30px;
}
.th-center { text-align: center; direction: rtl; }
.th-title {
    font-size: 54px;
    font-weight: 900;
    color: #ffffff;
    line-height: 1.3;
    text-shadow: 0 0 20px rgba(168,85,247,.6);
}
.th-sub { font-size: 24px; color: #7dd3fc; font-weight: 600; }
.grade-badge {
    direction: rtl;
    background: linear-gradient(135deg, #14206b, #1e2c8f);
    border: 2px solid #5b6cff;
    border-radius: 18px;
    padding: 12px 22px;
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
    box-shadow: 0 0 14px rgba(91,108,255,.5);
    white-space: nowrap;
}

/* ---------- هدفنا اليوم ---------- */
.goal-banner {
    display: flex;
    direction: ltr;
    align-items: center;
    justify-content: space-between;
    background: linear-gradient(120deg, #f5f3ff, #fbe4f5);
    border-radius: 22px;
    padding: 12px 30px;
    margin-bottom: 18px;
    box-shadow: 0 0 22px rgba(244,114,182,.35);
}
.gb-book { font-size: 62px; }
.gb-text { direction: rtl; text-align: center; flex: 1; }
.gb-title { font-size: 26px; font-weight: 900; color: #db2777; }
.gb-desc { font-size: 19px; font-weight: 700; color: #1e1b4b; }
.gb-eq {
    font-family: Georgia, serif !important;
    font-style: italic;
    font-size: 44px;
    color: #1e1b4b;
    background: linear-gradient(135deg, #f9a8d4, #f0abfc);
    border-radius: 60px;
    padding: 4px 38px;
}

/* ---------- القائمة الجانبية ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1245, #070a2c);
    border-right: 1px solid #3b2f8f;
    min-width: 290px !important;
    max-width: 290px !important;
}
section[data-testid="stSidebar"] .stButton button {
    width: 100%;
    direction: rtl;
    justify-content: flex-end !important;
    text-align: right;
    background: #161d5c !important;
    border: 1px solid #2f3a8f !important;
    color: #ffffff !important;
    border-radius: 16px !important;
    padding: 14px 16px !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton button p {
    text-align: right;
    font-size: 18px !important;
    font-weight: 700 !important;
    color: inherit !important;
}
section[data-testid="stSidebar"] button[kind="primary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(90deg, #f9a8d4, #f0abfc) !important;
    color: #2a0a4a !important;
    border: 1px solid #fbcfe8 !important;
    box-shadow: 0 0 16px rgba(244,114,182,.6) !important;
}
.side-footer {
    direction: rtl;
    text-align: right;
    margin-top: 30px;
    padding: 0 8px;
    color: #e9d5ff;
}
.side-footer .big { font-size: 22px; font-weight: 800; line-height: 1.8; }
.side-footer .small { font-size: 17px; color: #f9a8d4; margin-top: 18px; }

/* ---------- الأزرار العامة ---------- */
.stButton button {
    border-radius: 14px !important;
    border: 1px solid #f0abfc !important;
    background: linear-gradient(90deg, #f472b6, #c026d3) !important;
    color: white !important;
    font-family: 'Cairo', sans-serif !important;
    font-weight: 700 !important;
}
.stButton button:disabled { opacity: .45; }

.st-key-nav_prev button, .st-key-nav_next button {
    background: linear-gradient(135deg, #10206b, #1b2a8c) !important;
    border: 2px solid #5b6cff !important;
    border-radius: 999px !important;
    font-size: 18px !important;
}

div[class*="st-key-qopt"] button {
    background: #1e2a78 !important;
    border: 2px solid #3f4fc4 !important;
    border-radius: 14px !important;
    font-size: 22px !important;
    padding: 10px 0 !important;
}
div[class*="st-key-qopt"] button:hover {
    border-color: #f9a8d4 !important;
}

/* ---------- اللوحات ---------- */
.st-key-panel_plane, .st-key-panel_quiz, .st-key-panel_score, .st-key-panel_vector {
    background: linear-gradient(160deg, #141a5a, #0f1548);
    border: 2px solid #7c5cff;
    border-radius: 22px;
    padding: 14px 18px 18px 18px;
    box-shadow: 0 0 18px rgba(124,92,255,.35);
    margin-bottom: 14px;
}
.panel-head {
    direction: rtl;
    text-align: right;
    background: linear-gradient(90deg, #2a1f86, #1c2480);
    border-radius: 14px;
    padding: 10px 18px;
    font-size: 23px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 12px;
}

.z-card {
    direction: rtl;
    text-align: center;
    background: linear-gradient(135deg, #e9e5ff, #d9d3ff);
    border-radius: 16px;
    padding: 10px;
    margin-bottom: 10px;
}
.z-label { font-size: 20px; font-weight: 800; color: #1e1b4b; }
.z-value {
    direction: ltr;
    unicode-bidi: isolate;
    font-family: Georgia, serif !important;
    font-style: italic;
    font-size: 40px;
    font-weight: 700;
    color: #db2777;
}
.pill-row {
    display: flex;
    direction: rtl;
    align-items: center;
    justify-content: space-between;
    margin: 8px 4px;
    font-size: 18px;
    font-weight: 700;
    color: #f5f3ff;
}
.pill {
    direction: ltr;
    min-width: 90px;
    text-align: center;
    background: #fbcfe8;
    color: #be185d;
    border-radius: 10px;
    padding: 2px 14px;
    font-weight: 900;
}
.hint-box {
    direction: rtl;
    text-align: right;
    background: linear-gradient(135deg, #c9c2ff, #b9b0ff);
    color: #1e1b4b;
    border-radius: 14px;
    padding: 10px 14px;
    font-size: 16px;
    font-weight: 700;
    margin-top: 8px;
}

.quiz-q {
    direction: rtl;
    text-align: center;
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
    margin: 8px 0;
}
.quiz-eq {
    direction: ltr;
    unicode-bidi: isolate;
    text-align: center;
    font-family: Georgia, serif !important;
    font-style: italic;
    font-size: 34px;
    color: #ffffff;
    margin: 4px 0 12px 0;
}
.quiz-count {
    direction: rtl;
    text-align: center;
    color: #c4b5fd;
    font-size: 15px;
}
.fb {
    direction: rtl;
    text-align: center;
    border-radius: 14px;
    padding: 10px;
    margin-top: 10px;
    font-size: 20px;
    font-weight: 800;
    color: white;
}
.fb-ok { background: linear-gradient(135deg, #047857, #16a34a); border: 2px solid #4ade80; }
.fb-bad { background: linear-gradient(135deg, #991b1b, #e11d48); border: 2px solid #fb7185; }

.score-title { direction: rtl; text-align: center; font-size: 22px; font-weight: 800; color: #fff; }
.score-num { direction: ltr; text-align: center; font-size: 44px; font-weight: 900; color: #fde047; }
.score-num span { color: #ffffff; font-size: 34px; }
.score-msg { direction: rtl; text-align: center; font-size: 17px; color: #e9d5ff; }

/* ---------- البطاقات (اللغز والاكتشاف) ---------- */
.puzzle-title, .discover-header {
    direction: rtl;
    text-align: center;
    color: #f0abfc;
    font-size: 32px;
    font-weight: 900;
    padding: 14px;
    border-radius: 18px;
    background: linear-gradient(120deg, #180b55, #3910a5, #101c67);
    border: 2px solid #a855f7;
    box-shadow: 0 0 20px #8b5cf6;
    margin-bottom: 18px;
}
.puzzle-card, .discover-card {
    direction: rtl;
    text-align: center;
    background: linear-gradient(145deg, #f5f3ff, #ddd6fe);
    color: #17164f;
    border: 3px solid #c084fc;
    border-radius: 24px;
    padding: 24px;
    box-shadow: 0 0 25px rgba(168,85,247,0.5);
    margin-bottom: 15px;
}
.puzzle-equation {
    direction: ltr;
    display: inline-block;
    font-size: 48px;
    font-weight: 900;
    color: white;
    background: linear-gradient(135deg, #5418d5, #24106d);
    padding: 16px 44px;
    border-radius: 18px;
    box-shadow: 0 0 20px #9333ea;
    margin: 14px 0;
}
.puzzle-question, .discover-question {
    direction: rtl;
    text-align: center;
    font-size: 23px;
    font-weight: 800;
    color: #17164f;
    line-height: 2;
    margin: 10px 0;
}
.discover-equation {
    direction: ltr;
    text-align: center;
    color: white;
    font-size: 38px;
    font-weight: 800;
    background: linear-gradient(135deg, #581cdb, #24105d);
    border: 2px solid #c084fc;
    border-radius: 18px;
    padding: 18px;
    margin: 14px auto;
    box-shadow: 0 0 20px #9333ea;
}
.puzzle-hint, .discover-info {
    direction: rtl;
    text-align: right;
    background: linear-gradient(135deg, #10053d, #17256d);
    color: #e0e7ff;
    border: 2px solid #22d3ee;
    border-radius: 18px;
    padding: 20px;
    font-size: 19px;
    line-height: 2;
    box-shadow: 0 0 15px #6366f1;
    margin-top: 10px;
}
.puzzle-feedback {
    direction: rtl;
    text-align: center;
    font-size: 22px;
    font-weight: 800;
    padding: 16px;
    border-radius: 15px;
    margin: 12px 0;
    color: white;
}
.puzzle-success { background: linear-gradient(135deg, #064e3b, #059669); border: 2px solid #34d399; }
.puzzle-error { background: linear-gradient(135deg, #7f1d1d, #be123c); border: 2px solid #fb7185; }
.discover-step { direction: rtl; text-align: center; color: #e9d5ff; font-size: 18px; padding: 6px; }

/* ---------- الصفحة الرئيسية ---------- */
.home-hero {
    direction: rtl;
    text-align: center;
    background: linear-gradient(135deg, #17103e, #24205d);
    border: 2px solid #8b5cf6;
    border-radius: 22px;
    padding: 26px;
    box-shadow: 0 0 20px #6d28d9;
    margin-bottom: 16px;
    line-height: 2;
}
.home-hero .h { font-size: 30px; font-weight: 900; color: #f0abfc; }
.home-hero .p { font-size: 20px; color: #e9d5ff; }
.feat {
    direction: rtl;
    text-align: center;
    background: linear-gradient(145deg, #f5f3ff, #ddd6fe);
    border: 3px solid #c084fc;
    border-radius: 20px;
    padding: 18px 10px;
    color: #17164f;
    height: 100%;
}
.feat .ic { font-size: 40px; }
.feat .t { font-size: 21px; font-weight: 900; }
.feat .d { font-size: 16px; font-weight: 600; }

/* ---------- جدول الشكل الجبري ---------- */
.alg-def {
    direction: rtl;
    text-align: center;
    background: linear-gradient(145deg, #f5f3ff, #ddd6fe);
    color: #17164f;
    border: 3px solid #c084fc;
    border-radius: 22px;
    padding: 22px;
    font-size: 21px;
    font-weight: 700;
    line-height: 2;
    margin-bottom: 14px;
}
.tbl {
    width: 100%;
    border-collapse: collapse;
    direction: rtl;
    background: #121852;
    border-radius: 16px;
    overflow: hidden;
    border: 2px solid #7c5cff;
}
.tbl th {
    background: #2a1f86;
    color: #fff;
    padding: 12px;
    font-size: 19px;
}
.tbl td {
    padding: 12px;
    text-align: center;
    font-size: 21px;
    color: #f5f3ff;
    border-top: 1px solid #3b2f8f;
}
.tbl td.m { direction: ltr; unicode-bidi: isolate; color: #f9a8d4; font-weight: 800; }

/* ---------- نقاط التنقل ---------- */
.dots { display: flex; direction: ltr; justify-content: center; gap: 12px; margin-top: 16px; }
.dot { width: 15px; height: 15px; border-radius: 50%; background: #3b3f9a; }
.dot.on { background: #f472b6; box-shadow: 0 0 10px #f472b6; }

/* تصغير عرض التطبيق ككل ليتناسب مع مساحة الشاشة، دون تعديل أحجام الخطوط في التصميم */
#root {
    zoom: 0.85;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# أدوات مساعدة
# ==================================================

def html(code):
    """يعرض HTML بدون مسافات بادئة حتى لا يُفسَّر كـ code block"""
    cleaned = "\n".join(
        line.strip() for line in code.strip().splitlines() if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def ltr(text):
    """يعزل النص الرياضي ليظهر بالترتيب الصحيح داخل واجهة عربية"""
    return "\u2066" + text + "\u2069"


def fmt_num(v):
    return f"{v:g}".replace("-", "−")


def fmt_complex(a, b):
    imag = "i" if abs(b) == 1 else f"{fmt_num(abs(b))}i"
    if b == 0:
        return fmt_num(a)
    if a == 0:
        return ("−" if b < 0 else "") + imag
    sign = "+" if b > 0 else "−"
    return f"{fmt_num(a)} {sign} {imag}"


def ar(text, fallback=""):
    """يهيّئ النص العربي للرسم في matplotlib (وإلا يرجع للنص البديل)"""
    if HAS_AR:
        return get_display(arabic_reshaper.reshape(text), base_dir="R")
    return fallback or text


FOCUS_OPTIONS = {
    "✨ الكل": "all",
    "➡️ محور الأعداد الحقيقية": "real",
    "⬆️ محور الأعداد التخيلية": "imag",
    "📍 M صورة z": "image",
    "🏷️ z لاحقة M": "affix",
}

FOCUS_TEXT = {
    "all": "💡 اختر مفهومًا من الأعلى لتراه يتوهّج في المستوى!",
    "real": "➡️ <b>محور الفواصل</b> يسمى <b>محور الأعداد الحقيقية</b>: كل نقطة عليه لاحقتها عدد حقيقي <b>a</b>.",
    "imag": "⬆️ <b>محور التراتيب</b> يسمى <b>محور الأعداد التخيلية</b>: كل نقطة عليه لاحقتها <b>ib</b>.",
    "image": "📍 النقطة <b>M</b> هي <b>صورة</b> العدد المركب <b>z</b> في المستوى المركب.",
    "affix": "🏷️ العدد المركب <b>z = a + ib</b> هو <b>لاحقة</b> النقطة <b>M</b>.",
}


# ==================================================
# الصفحات وحالة الجلسة
# ==================================================

PAGES = [
    ("home", "🏠", "الرئيسية"),
    ("puzzle", "💡", "وضعية الانطلاق"),
    ("activity", "🕵️", "نشاط 01: ميلاد العدد i"),
    ("history", "📜", "تاريخ الأعداد المركبة"),
    ("discover", "🔍", "اكتشاف الأعداد المركبة"),
    ("algebraic", "🧮", "الشكل الجبري"),
 ("special", "📘", "حالات خاصة للعدد المركب"),
  ("example", "🏆", "المثال التطبيقي"),
    ("equal", "⚖️", "تساوي عددين مركبين"),
   
    ("plane", "📍", "المستوى المركب"),
    ("vector", "🚀", "التمثيل الشعاعي"),
  
]
KEYS = [p[0] for p in PAGES]

for _k, _v in {
    "page": "home",
    "discovery_step": 0,
    "quiz_idx": 0,
    "quiz_answers": {},
    "algebra_quiz_idx": 0,
    "algebra_quiz_answers": {},
    "puzzle_answer": None,
    "example_answers": {},
    "example_celebrated": set(),
    "history_sel": None,
}.items():
    st.session_state.setdefault(_k, _v)


def set_page(key):
    st.session_state.page = key


def step_page(delta):
    i = KEYS.index(st.session_state.page) + delta
    st.session_state.page = KEYS[max(0, min(len(KEYS) - 1, i))]


def discovery_move(delta):
    st.session_state.discovery_step = max(
        0, min(2, st.session_state.discovery_step + delta)
    )


def reset_point():
    st.session_state.real_slider = 1.0
    st.session_state.imag_slider = 1.0


def reset_vec():
    st.session_state.vec_real = 3.0
    st.session_state.vec_imag = 2.0


def pick(i, opt):
    if i not in st.session_state.quiz_answers:
        st.session_state.quiz_answers[i] = opt


def next_q():
    st.session_state.quiz_idx += 1


def restart_quiz():
    st.session_state.quiz_idx = 0
    st.session_state.quiz_answers = {}


# ==================================================
# أسئلة الاختبار
# ==================================================

QUIZ = [
    {
        "q": "ما هو الشكل الجبري للعدد المركب الذي جزؤه الحقيقي 3 وجزؤه التخيلي 2؟",
        "eq": None,
        "opts": ["2 + 3i", "3 + 2i", "3 − 2i", "2 − 3i"],
        "ans": "3 + 2i",
    },
    {
        "q": "ما قيمة مربع الوحدة التخيلية؟",
        "eq": "i² = ?",
        "opts": ["1", "−1", "i", "−i"],
        "ans": "−1",
    },
    {
        "q": "ما الجزء التخيلي للعدد المركب التالي؟",
        "eq": "z = 4 − 5i",
        "opts": ["4", "5", "−5", "−4"],
        "ans": "−5",
    },
    {
        "q": "ما طويلة العدد المركب التالي؟",
        "eq": "z = 3 + 4i",
        "opts": ["5", "7", "25", "1"],
        "ans": "5",
    },
    {
        "q": "ما العدد المركب الذي تمثله النقطة التالية في المستوى المركب؟",
        "eq": "M(−2 , 3)",
        "opts": ["−2 + 3i", "3 − 2i", "2 − 3i", "3 + 2i"],
        "ans": "−2 + 3i",
    },
]


# ==================================================
# أسئلة الشكل الجبري
# ==================================================
ALGEBRA_QUESTIONS = [
    {"q": "حدّدي الزوج الصحيح (a ، b) للعدد:", "eq": "z = 3 + 2i", "opts": ["a = 3 ، b = 2", "a = 2 ، b = 3", "a = 3 ، b = −2", "a = −3 ، b = 2"], "ans": "a = 3 ، b = 2", "explain": "الجزء الحقيقي هو 3، ومعامل i هو 2."},
    {"q": "حدّدي الزوج الصحيح (a ، b) للعدد:", "eq": "z = −1 + 4i", "opts": ["a = 4 ، b = −1", "a = −1 ، b = 4", "a = −1 ، b = −4", "a = 1 ، b = 4"], "ans": "a = −1 ، b = 4", "explain": "الجزء الحقيقي هو −1، والجزء التخيلي هو 4."},
    {"q": "ما الزوج الصحيح (a ، b) للعدد:", "eq": "z = 5 − i", "opts": ["a = 5 ، b = 1", "a = −5 ، b = −1", "a = 5 ، b = −1", "a = −1 ، b = 5"], "ans": "a = 5 ، b = −1", "explain": "−i تعني أن معامل i هو −1."},
    {"q": "ما الزوج الصحيح (a ، b) للعدد:", "eq": "z = −2i", "opts": ["a = −2 ، b = 0", "a = 0 ، b = −2", "a = 0 ، b = 2", "a = 2 ، b = 0"], "ans": "a = 0 ، b = −2", "explain": "لا يوجد حد حقيقي ظاهر، إذن a = 0."},
    {"q": "ما الزوج الصحيح (a ، b) للعدد:", "eq": "z = 7", "opts": ["a = 0 ، b = 7", "a = 7 ، b = 0", "a = 7 ، b = 1", "a = −7 ، b = 0"], "ans": "a = 7 ، b = 0", "explain": "العدد 7 حقيقي فقط، لذلك b = 0."},
]

def choose_algebra_answer(i, opt):
    if i not in st.session_state.algebra_quiz_answers:
        st.session_state.algebra_quiz_answers[i] = opt

def next_algebra_question():
    if st.session_state.algebra_quiz_idx < len(ALGEBRA_QUESTIONS) - 1:
        st.session_state.algebra_quiz_idx += 1

def reset_algebra_quiz():
    st.session_state.algebra_quiz_idx = 0
    st.session_state.algebra_quiz_answers = {}

def choose_puzzle_answer(opt):
    st.session_state.puzzle_answer = opt

# ==================================================
# الترويسة وهدف اليوم
# ==================================================

def show_header():
    html("""
    <div class="top-header">
        <div class="th-side"><div class="i-logo">i</div></div>
        <div class="th-center">
            <div class="th-title">الأعداد المركبة</div>
            <div class="th-sub">اكتشف .. حلّ .. اختبر</div>
        </div>
        <div class="th-side right">
            <div class="grade-badge">🎓 السنة الثالثة ثانوي</div>
        </div>
    </div>
    """)

    html("""
    <div class="goal-banner">
        <div class="gb-book">📚</div>
        <div class="gb-text">
            <div class="gb-title">🎯 هدفنا اليوم:</div>
            <div class="gb-desc">فهم مفهوم العدد المركب واستعماله في التمثيل والحساب.</div>
        </div>
        <div class="gb-eq">z = a + bi</div>
    </div>
    """)


# ==================================================
# القائمة الجانبية
# ==================================================

def show_sidebar():
    with st.sidebar:
        for key, icon, title in PAGES:
            st.button(
                f"{icon}  {title}",
                key=f"nav_{key}",
                use_container_width=True,
                type="primary" if st.session_state.page == key else "secondary",
                on_click=set_page,
                args=(key,),
            )

        html("""
        <div class="side-footer">
            <div class="big">الرياضيات ...<br>مفتاح التفكير</div>
            <div class="small">♡ معاً نحو التميز</div>
        </div>
        """)


# ==================================================
# الصفحة: الرئيسية
# ==================================================

def show_home():
    html("""
    <div class="home-hero">
        <div class="h">👋 مرحبًا بك في مختبر الأعداد المركبة</div>
        <div class="p">
            سنبدأ بلغز يطرح مشكلة، ثم نكتشف عددًا جديدًا يحلّها،
            ثم نجرّب بأنفسنا في المستوى المركب ونختبر معلوماتنا.
        </div>
    </div>
    """)

    c1, c2, c3 = st.columns(3)
    with c1:
        html("""
        <div class="feat">
            <div class="ic">💡</div>
            <div class="t">وضعية الانطلاق</div>
            <div class="d">لغز يكشف حدود الأعداد الحقيقية</div>
        </div>
        """)
    with c2:
        html("""
        <div class="feat">
            <div class="ic">🔍</div>
            <div class="t">الاكتشاف</div>
            <div class="d">نعرّف الوحدة التخيلية i</div>
        </div>
        """)
    with c3:
        html("""
        <div class="feat">
            <div class="ic">📍</div>
            <div class="t">المستوى المركب</div>
            <div class="d">نمثّل العدد المركب كنقطة ونختبر معلوماتنا</div>
        </div>
        """)

    st.write("")
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        st.button(
            "🚀 ابدأ الرحلة",
            key="start_journey",
            use_container_width=True,
            on_click=set_page,
            args=("puzzle",),
        )


# ==================================================
# الصفحة: وضعية الانطلاق (اللغز)
# ==================================================

def show_puzzle():
    col_lesson, col_quiz = st.columns([1.6, 1], gap="medium")

    with col_lesson:
        with st.container(key="panel_plane"):
            html('<div class="panel-head">🧩 وضعية الانطلاق: اللغز الرياضي</div>')
            html("""
            <div class="puzzle-card">
                <div style="font-size:25px;font-weight:800;">اكتشف التحدي!</div>
                <div class="puzzle-equation">x² + 1 = 0</div>
                <div class="puzzle-question">🤔 هل توجد قيمة حقيقية للعدد x تحقق المعادلة؟</div>
            </div>
            <div class="puzzle-hint">
                💡 تذكّر: مربع أي عدد حقيقي موجب أو يساوي صفرًا، لذلك لا يمكن أن يكون مربع عدد حقيقي مساويًا للعدد −1.
                <br><br>فهل توجد مجموعة أوسع من الأعداد تسمح بحل هذه المعادلة؟
            </div>
            """)
            with st.expander("💡 أحتاج إلى تلميح"):
                html("""<div class="puzzle-hint">
                (+1)² = 1 &nbsp;&nbsp; و &nbsp;&nbsp; (−1)² = 1
                <br>هل يمكن أن نحصل على −1 باستعمال عدد حقيقي؟
                </div>""")

    with col_quiz:
        with st.container(key="panel_quiz"):
            html('<div class="panel-head">❓ اختبر معلوماتك</div>')
            html('<div class="quiz-count">السؤال 1 من 1</div>')
            html('<div class="quiz-q">هل توجد قيمة حقيقية تحقق المعادلة x² + 1 = 0 ؟</div>')
            options = [
                "لا، لا توجد قيمة حقيقية تحقق المعادلة.",
                "نعم، x = 1",
                "نعم، x = −1",
                "نعم، x = 0",
            ]
            for row in range(0, 4, 2):
                cols = st.columns(2)
                for offset, col in enumerate(cols):
                    j = row + offset
                    opt = options[j]
                    label = opt
                    if st.session_state.puzzle_answer is not None:
                        if opt == options[0]: label += "  ✅"
                        elif opt == st.session_state.puzzle_answer: label += "  ❌"
                    with col:
                        st.button(label, key=f"puzzle_option_{j}", use_container_width=True,
                                  disabled=st.session_state.puzzle_answer is not None,
                                  on_click=choose_puzzle_answer, args=(opt,))
            if st.session_state.puzzle_answer is not None:
                if st.session_state.puzzle_answer == options[0]:
                    html('<div class="puzzle-feedback puzzle-success">🎉 إجابة صحيحة! لا يوجد عدد حقيقي مربعه يساوي −1. وهذا يقودنا إلى اكتشاف الأعداد المركبة.</div>')
                else:
                    html('<div class="puzzle-feedback puzzle-error">❌ ليست الإجابة الصحيحة. تذكّري أن مربع 1 ومربع −1 يساوي 1.</div>')
                st.button("🔄 إعادة المحاولة", key="puzzle_retry", use_container_width=True,
                          on_click=lambda: st.session_state.update({"puzzle_answer": None}))


# ==================================================
# الصفحة: تاريخ الأعداد المركبة
# ==================================================

HISTORY_IMG = "history.gif"   # الصورة توضع في نفس مجلد هذا الملف

# box = (مركز x، مركز y، نصف القطر) داخل صورة التايم لاين
SCIENTISTS = [
    {
        "key": "cardano", "name": "Cardano", "ar": "كاردانو", "year": 1545,
        "box": (98, 197, 64),
        "title": "الحاجة إلى أعداد «مستحيلة»",
        "text": "كان يحلّ معادلات من الدرجة الثالثة، فصادف في الحل جذورًا "
                "لأعداد «مستحيلة» (جذر عدد سالب). لم يؤمن بها، لكنه استعملها "
                "كحيلة حسابية للوصول إلى الحل.",
    },
    {
        "key": "bombelli", "name": "Bombelli", "ar": "بومبيلي", "year": 1572,
        "box": (370, 185, 64),
        "title": "أول قواعد الحساب",
        "text": "وضع أول قواعد لإجراء الحساب على هذه الأعداد، "
                "وبيّن أنها تعطي في النهاية حلولًا حقيقية صحيحة للمعادلات.",
    },
    {
        "key": "euler", "name": "Euler", "ar": "أويلر", "year": 1777,
        "box": (653, 190, 64),
        "title": "الرمز i والعلاقة الشهيرة",
        "text": "أعطى الرمز i للوحدة التخيلية، واكتشف العلاقة الجميلة "
                "التي تجمع أهم الأعداد في الرياضيات:",
        "latex": r"e^{i\pi} + 1 = 0",
    },
    {
        "key": "gauss", "name": "Gauss", "ar": "غاوس", "year": 1831,
        "box": (902, 198, 64),
        "title": "التمثيل الهندسي",
        "text": "مثّل العدد المركب هندسيًا في المستوى (النقطة M(a , b))، "
                "فاقتنع العلماء بوجود هذه الأعداد وبدأ استعمالها على نطاق واسع.",
    },
]


@st.cache_data(show_spinner=False)
def scientist_portrait(path, cx, cy, r):
    """يقصّ صورة دائرية للعالم من صورة التايم لاين"""
    img = Image.open(path).convert("RGB")
    crop = img.crop((cx - r, cy - r, cx + r, cy + r)).resize((220, 220))
    mask = Image.new("L", (220, 220), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 219, 219), fill=255)
    out = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    out.paste(crop, (0, 0), mask)
    return out


def select_scientist(key):
    # الضغط مرة ثانية على نفس العالم يخفي البطاقة
    st.session_state.history_sel = (
        None if st.session_state.history_sel == key else key
    )


def show_history():
    html("""
    <div class="discover-header">📜 رحلة عبر تاريخ الأعداد المركبة</div>
    <div class="discover-step">اضغط على اسم العالم لتكتشف دوره في ظهور الأعداد المركبة</div>
    """)

    has_img = os.path.exists(HISTORY_IMG)
    if not has_img:
        st.warning(f"ضع الصورة باسم «{HISTORY_IMG}» في نفس مجلد التطبيق لتظهر صور العلماء.")

    # العلماء من اليسار إلى اليمين كما في الصورة الأصلية
    cols = st.columns(4, gap="medium")
    for col, s in zip(cols, SCIENTISTS):
        with col:
            if has_img:
                cx, cy, r = s["box"]
                st.image(scientist_portrait(HISTORY_IMG, cx, cy, r), use_container_width=True)
            else:
                html('<div style="text-align:center;font-size:90px;">🧑‍🔬</div>')
            html(f'<div style="text-align:center;font-size:20px;font-weight:900;'
                 f'color:#f0abfc;direction:ltr;">{s["year"]}</div>')
            st.button(
                f'{s["ar"]} · {s["name"]}',
                key=f'hist_{s["key"]}',
                use_container_width=True,
                type="primary" if st.session_state.history_sel == s["key"] else "secondary",
                on_click=select_scientist,
                args=(s["key"],),
            )

    sel = st.session_state.history_sel
    st.write("")
    if sel is None:
        html('<div class="discover-info">👆 اختر عالمًا من الأعلى لتظهر لك قصته.</div>')
    else:
        s = next(x for x in SCIENTISTS if x["key"] == sel)
        html(f"""
        <div class="puzzle-card">
            <div style="font-size:24px;font-weight:900;color:#be185d;">
                {s["ar"]} ({s["name"]}) — سنة {s["year"]}
            </div>
            <div class="puzzle-question">{s["title"]}</div>
            <div style="font-size:21px;font-weight:700;line-height:2;">{s["text"]}</div>
        </div>
        """)
        if "latex" in s:
            st.latex(s["latex"])


# ==================================================
# الصفحة: اكتشاف الأعداد المركبة
# ==================================================

def show_discovery():
    step = st.session_state.discovery_step

    html("""
    <div class="discover-header">✨ رحلة اكتشاف الأعداد المركبة</div>
    """)

    html(f"""
    <div class="discover-step">مرحلة الاكتشاف {step + 1} من 3</div>
    """)

    st.progress((step + 1) / 3)

    if step == 0:
        html("""
        <div class="discover-card">تذكر
            <div class="discover-question">🔍اللغز </div>
            <div class="discover-equation">x² + 1 = 0</div>
            <div class="discover-question">
                بعد نقل العدد 1 إلى الطرف الآخر، نحصل على:
            </div>
            <div class="discover-equation">x² = −1</div>
            <div class="discover-question">
                هل يوجد عدد حقيقي مربعه يساوي −1؟
            </div>
        </div>
        """)

        html("""
        <div class="discover-info">
            💡 <b>تذكّر:</b>
            <br>
            مربع أي عدد حقيقي موجب أو يساوي صفرًا.
            <br>
            لذلك لا يمكن أن يكون مربع عدد حقيقي مساويًا للعدد −1.
            <br><br>
            🤔 هل نتوقف هنا أم نبحث عن مجموعة أعداد جديدة؟
        </div>
        """)

    elif step == 1:
        html("""
        <div class="discover-card">
            <div class="discover-question">
                🚀 هل يمكن توسيع مجموعة الأعداد؟
            </div>
            <div class="discover-question">
                بما أن المعادلة لا تقبل حلًا في الأعداد الحقيقية،
                ماذا لو أنشأنا عددًا جديدًا يسمح بحلها؟
            </div>
            <div class="discover-equation">?² = −1</div>
            <div class="discover-question">
                نبحث عن عدد جديد تكون خاصيته أن مربعه يساوي −1.
            </div>
        </div>
        """)

        html("""
        <div class="discover-info">
            🔍 <b>فكرة الاكتشاف:</b>
            <br>
            بدل أن نعتبر المعادلة مستحيلة الحل،
            نوسّع مجموعة الأعداد ونعرّف عددًا جديدًا
            له خاصية مميزة.
            <br><br>
            هذا العدد سيكون أساسًا لاكتشاف عالم الأعداد المركبة!
        </div>
        """)

    else:
        html("""
        <div class="discover-card">
            <div class="discover-question">🌟 اكتشاف الوحدة التخيلية</div>
            <div class="discover-question">
                نعرّف عددًا جديدًا نرمز له بالحرف i، بحيث:
            </div>
            <div class="discover-equation">i² = −1</div>
            <div class="discover-equation">i = √−1</div>
            <div class="discover-question">
                يسمى هذا العدد الوحدة التخيلية، ومنه نفتح الباب
                إلى مجموعة الأعداد المركبة.
            </div>
        </div>
        """)

        st.success("🎉 لقد اكتشفنا الوحدة التخيلية i!")

    c_prev, _, c_next = st.columns([1, 1, 1])

    with c_prev:
        st.button(
            "⬅️ المرحلة السابقة",
            key="discovery_prev",
            use_container_width=True,
            disabled=step == 0,
            on_click=discovery_move,
            args=(-1,),
        )

    with c_next:
        st.button(
            "المرحلة التالية ➡️",
            key="discovery_next",
            use_container_width=True,
            disabled=step == 2,
            on_click=discovery_move,
            args=(1,),
        )


# ==================================================
# الصفحة: الشكل الجبري
# ==================================================

def show_algebraic():
    st.session_state.setdefault("algebra_quiz_idx", 0)
    st.session_state.setdefault("algebra_quiz_answers", {})
    col_lesson, col_quiz = st.columns([1.6, 1], gap="medium")

    with col_lesson:
        with st.container(key="panel_plane"):
            html('<div class="panel-head">🧮 الشكل الجبري للعدد المركب</div>')
            html("""
            <div class="alg-def">
                كل عدد مركب z يكتب على الشكل:
                <div class="discover-equation">z = a + bi</div>
                حيث a و b عددان حقيقيان، و i² = −1.
                <br>a هو <b>الجزء الحقيقي</b> Re(z)، و b هو <b>الجزء التخيلي</b> Im(z).
            </div>

            """)

    with col_quiz:
        idx = st.session_state.algebra_quiz_idx
        item = ALGEBRA_QUESTIONS[idx]
        answers = st.session_state.algebra_quiz_answers
        answered = idx in answers
        with st.container(key="panel_quiz"):
            html('<div class="panel-head">❓ اختبر معلوماتك</div>')
            html(f'<div class="quiz-count">السؤال {idx + 1} من {len(ALGEBRA_QUESTIONS)}</div>')
            html(f'<div class="quiz-q">{item["q"]}</div><div class="quiz-eq">{item["eq"]}</div>')
            for row in range(0, 4, 2):
                cols = st.columns(2)
                for offset, col in enumerate(cols):
                    j = row + offset
                    opt = item["opts"][j]
                    label = ltr(opt)
                    if answered:
                        if opt == item["ans"]: label += "  ✅"
                        elif opt == answers[idx]: label += "  ❌"
                    with col:
                        st.button(label, key=f"algebra_opt_{idx}_{j}", use_container_width=True,
                                  disabled=answered, on_click=choose_algebra_answer, args=(idx, opt))
            if answered:
                if answers[idx] == item["ans"]:
                    html(f'<div class="puzzle-feedback puzzle-success">🎉 إجابة صحيحة!<br>{item["explain"]}</div>')
                else:
                    html(f'<div class="puzzle-feedback puzzle-error">❌ إجابة غير صحيحة.<br>الإجابة الصحيحة: {ltr(item["ans"])}<br>{item["explain"]}</div>')
            nav1, nav2 = st.columns(2)
            with nav1:
                st.button("السؤال التالي ➡️", key=f"algebra_next_{idx}", use_container_width=True,
                          disabled=(not answered or idx == len(ALGEBRA_QUESTIONS) - 1),
                          on_click=next_algebra_question)
            with nav2:
                st.button("🔄 إعادة الاختبار", key="algebra_reset", use_container_width=True,
                          on_click=reset_algebra_quiz)
            correct = sum(1 for i, answer in answers.items() if answer == ALGEBRA_QUESTIONS[i]["ans"])
            score = round(correct / len(ALGEBRA_QUESTIONS) * 100)
            msg = "ابدئي الاختبار واجمعي نقاطك!" if not answers else ("ممتاز! كل إجاباتك صحيحة" if score == 100 else "واصلي المحاولة والتعلم")
            with st.container(key="panel_score"):
                html(f'<div class="score-title">نتيجتك</div><div class="score-num">⭐ {score} <span>/ 100</span></div><div class="score-msg">{msg}</div>')


# ==================================================
# الصفحة: حالات خاصة للعدد المركب
# ==================================================
def set_special_answer(i, opt):
    if i not in st.session_state.special_answers:
        st.session_state.special_answers[i] = opt


def next_special_question():
    if st.session_state.special_quiz_idx < len(SPECIAL_QUESTIONS) - 1:
        st.session_state.special_quiz_idx += 1


def reset_special_quiz():
    st.session_state.special_quiz_idx = 0
    st.session_state.special_answers = {}


SPECIAL_QUESTIONS = [
    {
        "q": "متى يكون العدد المركب حقيقياً؟",
        "opts": ["a = 0", "b = 0", "a = b = 0", "b = 1"],
        "ans": "b = 0",
        "explain": "يكون العدد المركب حقيقياً عندما يكون جزؤه التخيلي معدوماً."
    },
    {
        "q": "متى يكون العدد المركب تخيلياً صرفاً؟",
        "opts": ["a = 0", "b = 0", "a = 1", "a = b = 0"],
        "ans": "a = 0",
        "explain": "يكون العدد المركب تخيلياً صرفاً عندما يكون جزؤه الحقيقي معدوماً."
    },
    {
        "q": "متى يكون العدد المركب معدوماً؟",
        "opts": ["a = 0 فقط", "b = 0 فقط", "a = 0 و b = 0", "a = b"],
        "ans": "a = 0 و b = 0",
        "explain": "يكون العدد المركب معدوماً عندما ينعدم جزؤه الحقيقي وجزؤه التخيلي معاً."
    },
]


def show_special_numbers():
    st.session_state.setdefault("special_quiz_idx", 0)
    st.session_state.setdefault("special_answers", {})

    col_lesson, col_quiz = st.columns([1.6, 1], gap="medium")

    with col_lesson:
        with st.container(key="panel_plane"):
            html('<div class="panel-head">📘 حالات خاصة للعدد المركب</div>')

            html("""
            <div class="alg-def" style="direction:rtl;text-align:right;">
                <b>1- العدد المركب الحقيقي:</b><br>
                إذا كان b = 0 نقول إن العدد المركب z حقيقي.
                <div class="discover-equation">مثال: z = 5</div>
                <hr>
                <b>2- العدد التخيلي الصرف:</b><br>
                إذا كان a = 0 نقول إن العدد المركب z تخيلي صرف.
                <div class="discover-equation">مثال: z = 3i</div>
                <hr>
                <b>3- العدد المركب المعدوم:</b><br>
                يكون z معدوماً إذا وفقط إذا كان جزؤه الحقيقي وجزؤه التخيلي معدومين معاً.
                <div class="discover-equation">a = 0 و b = 0</div>
                <div class="discover-equation">z = 0 + 0i = 0</div>
            </div>
            """)

    with col_quiz:
        idx = st.session_state.special_quiz_idx
        item = SPECIAL_QUESTIONS[idx]
        answers = st.session_state.special_answers
        answered = idx in answers

        with st.container(key="panel_quiz"):
            html('<div class="panel-head">❓ اختبر معلوماتك</div>')
            html(f"""
            <div class="quiz-count">السؤال {idx + 1} من {len(SPECIAL_QUESTIONS)}</div>
            <div class="quiz-q">{item["q"]}</div>
            """)

            for row in range(0, 4, 2):
                cols = st.columns(2)
                for offset, col in enumerate(cols):
                    j = row + offset
                    opt = item["opts"][j]
                    label = ltr(opt)
                    if answered:
                        if opt == item["ans"]:
                            label += "  ✅"
                        elif opt == answers[idx]:
                            label += "  ❌"
                    with col:
                        st.button(
                            label,
                            key=f"special_opt_{idx}_{j}",
                            use_container_width=True,
                            disabled=answered,
                            on_click=set_special_answer,
                            args=(idx, opt),
                        )

            if answered:
                if answers[idx] == item["ans"]:
                    html(f'<div class="puzzle-feedback puzzle-success">🎉 إجابة صحيحة!<br>{item["explain"]}</div>')
                else:
                    html(f'<div class="puzzle-feedback puzzle-error">❌ إجابة غير صحيحة.<br>الإجابة الصحيحة: {item["ans"]}<br>{item["explain"]}</div>')

            nav1, nav2 = st.columns(2)
            with nav1:
                st.button(
                    "السؤال التالي ➡️",
                    key=f"special_next_{idx}",
                    use_container_width=True,
                    disabled=(not answered or idx == len(SPECIAL_QUESTIONS) - 1),
                    on_click=next_special_question,
                )
            with nav2:
                st.button(
                    "🔄 إعادة الاختبار",
                    key="special_reset",
                    use_container_width=True,
                    on_click=reset_special_quiz,
                )

        correct = sum(
            1 for i, answer in answers.items()
            if answer == SPECIAL_QUESTIONS[i]["ans"]
        )
        score = round(correct / len(SPECIAL_QUESTIONS) * 100)
        if not answers:
            msg = "ابدئي الاختبار واجمعي نقاطك!"
        elif score == 100:
            msg = "ممتاز! كل إجاباتك صحيحة"
        else:
            msg = "واصلي المحاولة والتعلم"

        with st.container(key="panel_score"):
            html(f"""
            <div class="score-title">نتيجتك</div>
            <div class="score-num">⭐ {score} <span>/ 100</span></div>
            <div class="score-msg">{msg}</div>
            """)


# ==================================================
# الصفحة: المستوى المركب
# ==================================================

def draw_plane(a, b, focus="all"):
    lim = 5
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    fig.patch.set_facecolor("#f5f3ff")
    ax.set_facecolor("#faf9ff")

    ax.set_xlim(-lim - 0.7, lim + 0.9)
    ax.set_ylim(-lim - 0.9, lim + 1.1)
    ax.set_xticks(range(-lim, lim + 1))
    ax.set_yticks(range(-lim, lim + 1))
    ax.grid(True, color="#d8d4f2", linestyle="-", linewidth=0.8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors="#1e1b4b", labelsize=10, length=0)

    # ---------- المحوران (مع توهّج عند التركيز) ----------
    dark, green, orange = "#1e1b4b", "#16a34a", "#f59e0b"

    if focus == "real":
        ax.axhline(0, color=green, linewidth=14, alpha=0.18, zorder=2)
    ax.axhline(0, color=green if focus == "real" else dark,
               linewidth=4 if focus == "real" else 2, zorder=3)

    if focus == "imag":
        ax.axvline(0, color=orange, linewidth=14, alpha=0.2, zorder=2)
    ax.axvline(0, color=orange if focus == "imag" else dark,
               linewidth=4 if focus == "imag" else 2, zorder=3)

    # ---------- أسماء المحورين ----------
    c_real = green if focus in ("all", "real") else "#a3a3c2"
    c_imag = "#d97706" if focus in ("all", "imag") else "#a3a3c2"

    ax.text(lim + 0.8, 0.3, ar("محور الأعداد الحقيقية", "Real axis"),
            fontsize=10, fontweight="bold", color=c_real,
            ha="right", va="bottom")
    ax.text(0.3, lim + 0.75, ar("محور الأعداد التخيلية", "Imaginary axis"),
            fontsize=10, fontweight="bold", color=c_imag,
            ha="left", va="center")
    ax.text(lim + 0.45, -0.75, "Re", fontsize=13, fontweight="bold", color="#be185d")
    ax.text(0.25, lim + 0.2, "Im", fontsize=13, fontweight="bold", color="#be185d")

    # ---------- مسقطا M ----------
    ax.plot([a, a], [0, b], linestyle="--", color="#f472b6", linewidth=1.8, zorder=4)
    ax.plot([0, a], [b, b], linestyle="--", color="#f472b6", linewidth=1.8, zorder=4)

    # القيمتان a و b على المحورين
    ax.scatter([a], [0], color=green, s=60, zorder=6)
    ax.scatter([0], [b], color=orange, s=60, zorder=6)
    ax.text(a, -0.55 if b >= 0 else 0.35, f"a = {fmt_num(a)}",
            color=green, fontsize=10, fontweight="bold", ha="center")
    ax.text(0.2, b + (0.25 if b >= 0 else -0.55), f"b = {fmt_num(b)}",
            color="#d97706", fontsize=10, fontweight="bold")

    # ---------- النقطة M (هالة عند التركيز) ----------
    if focus in ("image", "affix"):
        ax.scatter([a], [b], s=900, color="#ec4899", alpha=0.15, zorder=4)
        ax.scatter([a], [b], s=450, color="#ec4899", alpha=0.25, zorder=4)
    ax.scatter([a], [b], color="#ec4899", s=140, zorder=7,
               edgecolors="white", linewidths=2)

    ax.annotate(
        f"M({fmt_num(a)}, {fmt_num(b)})", (a, b),
        xytext=(12, 12), textcoords="offset points",
        fontsize=12, fontweight="bold", color=dark, zorder=8,
        bbox=dict(boxstyle="round,pad=0.4", fc="#fce7f3", ec="#f9a8d4"),
    )

    # ---------- سهم توضيحي (صورة / لاحقة) ----------
    sx = 1 if a <= 0 else -1
    sy = -1 if b > 0 else 1
    arrow = dict(arrowstyle="-|>", color="#7c3aed", lw=2.4,
                 connectionstyle="arc3,rad=0.3")

    if focus == "image":
        ax.annotate(
            ar("النقطة M هي صورة العدد z", "M is the image of z"), (a, b),
            xytext=(70 * sx, 60 * sy), textcoords="offset points",
            fontsize=12, fontweight="bold", color="white", ha="center",
            arrowprops=arrow, zorder=9,
            bbox=dict(boxstyle="round,pad=0.5", fc="#7c3aed", ec="#c4b5fd"),
        )
    elif focus == "affix":
        label = ar("العدد z لاحقة النقطة M", "z is the affix of M")
        label += "\n" + f"z = {fmt_complex(a, b)}"
        ax.annotate(
            label, (a, b),
            xytext=(70 * sx, 60 * sy), textcoords="offset points",
            fontsize=12, fontweight="bold", color="white", ha="center",
            arrowprops=arrow, zorder=9,
            bbox=dict(boxstyle="round,pad=0.5", fc="#0ea5e9", ec="#bae6fd"),
        )

    ax.set_aspect("equal")
    fig.tight_layout()
    return fig


def draw_vector(a, b, show_circle=True):
    lim = 5
    fig, ax = plt.subplots(figsize=(6, 5.4))
    fig.patch.set_facecolor("#f5f3ff")
    ax.set_facecolor("#faf9ff")

    ax.set_xlim(-lim - 0.7, lim + 0.9)
    ax.set_ylim(-lim - 0.7, lim + 0.9)
    ax.set_xticks(range(-lim, lim + 1))
    ax.set_yticks(range(-lim, lim + 1))
    ax.grid(True, color="#d8d4f2", linewidth=0.8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(0, color="#1e1b4b", linewidth=2)
    ax.axvline(0, color="#1e1b4b", linewidth=2)
    ax.tick_params(colors="#1e1b4b", labelsize=10, length=0)

    r = (a ** 2 + b ** 2) ** 0.5

    # دائرة مركزها O ونصف قطرها |z|
    if show_circle and r > 0:
        t = np.linspace(0, 2 * np.pi, 300)
        ax.plot(r * np.cos(t), r * np.sin(t), color="#c4b5fd",
                linestyle=":", linewidth=1.6)

    # مسقطا M
    ax.plot([a, a], [0, b], linestyle="--", color="#f9a8d4", linewidth=1.4)
    ax.plot([0, a], [b, b], linestyle="--", color="#f9a8d4", linewidth=1.4)

    # شعاعا الوحدة u و v
    for (x, y, lab, off) in [(1, 0, r"$\vec{u}$", (0, -0.55)),
                             (0, 1, r"$\vec{v}$", (-0.55, 0))]:
        ax.add_patch(FancyArrowPatch((0, 0), (x, y), arrowstyle="-|>",
                                     mutation_scale=16, color="#6366f1",
                                     linewidth=2.4, zorder=4))
        ax.text(x + off[0], y + off[1], lab, fontsize=14, color="#4338ca")

    # الشعاع OM
    if r > 1e-9:
        ax.add_patch(FancyArrowPatch((0, 0), (a, b), arrowstyle="-|>",
                                     mutation_scale=22, color="#ec4899",
                                     linewidth=3.2, zorder=5))
        theta = np.degrees(np.arctan2(b, a)) % 360
        rad = min(0.9, r * 0.5)
        ax.add_patch(Arc((0, 0), 2 * rad, 2 * rad, theta1=0, theta2=theta,
                         color="#8b5cf6", linewidth=2.4))
        mid = np.radians(theta / 2)
        ax.text(1.25 * rad * np.cos(mid), 1.25 * rad * np.sin(mid),
                r"$\theta$", fontsize=14, color="#6d28d9",
                ha="center", va="center")

    ax.scatter([0], [0], color="#1e1b4b", s=60, zorder=6)
    ax.text(-0.45, -0.55, "O", fontsize=13, fontweight="bold", color="#1e1b4b")
    ax.scatter([a], [b], color="#ec4899", s=150, zorder=7,
               edgecolors="white", linewidths=2)
    ax.annotate(f"M({fmt_num(a)}, {fmt_num(b)})", (a, b),
                xytext=(12, 12), textcoords="offset points",
                fontsize=12, fontweight="bold", color="#1e1b4b",
                bbox=dict(boxstyle="round,pad=0.4", fc="#fce7f3", ec="#f9a8d4"))

    ax.text(lim + 0.45, -0.7, "Re", fontsize=13, fontweight="bold", color="#be185d")
    ax.text(0.2, lim + 0.35, "Im", fontsize=13, fontweight="bold", color="#be185d")

    ax.set_aspect("equal")
    fig.tight_layout()
    return fig


def show_quiz_panel():
    idx = st.session_state.quiz_idx
    answers = st.session_state.quiz_answers
    item = QUIZ[idx]
    answered = idx in answers

    with st.container(key="panel_quiz"):
        html("""
        <div class="panel-head">❓ اختبر معلوماتك</div>
        """)

        html(f"""
        <div class="quiz-count">السؤال {idx + 1} من {len(QUIZ)}</div>
        <div class="quiz-q">{item["q"]}</div>
        """)

        if item["eq"]:
            html(f"""
            <div class="quiz-eq">{item["eq"]}</div>
            """)

        for row in range(0, 4, 2):
            cols = st.columns(2)
            for offset, col in enumerate(cols):
                j = row + offset
                opt = item["opts"][j]
                label = ltr(opt)

                if answered:
                    if opt == item["ans"]:
                        label += "  ✅"
                    elif opt == answers[idx]:
                        label += "  ❌"

                with col:
                    st.button(
                        label,
                        key=f"qopt_{idx}_{j}",
                        use_container_width=True,
                        disabled=answered,
                        on_click=pick,
                        args=(idx, opt),
                    )

        if answered:
            if answers[idx] == item["ans"]:
                html("""
                <div class="fb fb-ok">✔ إجابة صحيحة! أحسنت ⭐</div>
                """)
            else:
                html(f"""
                <div class="fb fb-bad">
                    ✖ إجابة خاطئة
                    <br>
                    الجواب الصحيح: <span style="direction:ltr;unicode-bidi:isolate;">{ltr(item["ans"])}</span>
                </div>
                """)

            st.write("")
            if idx < len(QUIZ) - 1:
                st.button(
                    "السؤال التالي ➡️",
                    key="quiz_next",
                    use_container_width=True,
                    on_click=next_q,
                )
            else:
                st.button(
                    "🔄 إعادة الاختبار",
                    key="quiz_restart",
                    use_container_width=True,
                    on_click=restart_quiz,
                )


def show_score_panel():
    answers = st.session_state.quiz_answers
    correct = sum(1 for i, a in answers.items() if a == QUIZ[i]["ans"])
    score = correct * 20

    if not answers:
        msg = "ابدأ الاختبار وجمّع نقاطك!"
    elif score >= 80:
        msg = "ممتاز! استمر في التعلم"
    elif score >= 50:
        msg = "جيد، واصل المحاولة"
    else:
        msg = "لا بأس، حاول مرة أخرى فأنت قادر!"

    with st.container(key="panel_score"):
        html(f"""
        <div class="score-title">نتيجتك</div>
        <div class="score-num">⭐ {score} <span>/ 100</span></div>
        <div class="score-msg">{msg}</div>
        """)


def show_plane():
    st.session_state.setdefault("real_slider", 1.0)
    st.session_state.setdefault("imag_slider", 1.0)

    a = st.session_state.real_slider
    b = st.session_state.imag_slider
    modulus = (a ** 2 + b ** 2) ** 0.5

    col_main, col_side = st.columns([1.6, 1], gap="medium")

    with col_main:
        with st.container(key="panel_plane"):
            html("""
            <div class="panel-head">📊 المستوى المركب</div>
            """)

            choice = st.radio(
                "🔍 اكتشف المفاهيم:",
                list(FOCUS_OPTIONS.keys()),
                horizontal=True,
                key="plane_focus",
            )
            focus = FOCUS_OPTIONS[choice]

            c_plot, c_info = st.columns([1.4, 1])

            with c_plot:
                fig = draw_plane(a, b, focus)
                st.pyplot(fig)
                plt.close(fig)

            with c_info:
                html(f"""
                <div class="z-card">
                    <div class="z-label">العدد المركب (لاحقة M):</div>
                    <div class="z-value">z = {fmt_complex(a, b)}</div>
                </div>
                <div class="pill-row">
                    <span>الجزء الحقيقي :</span>
                    <span class="pill">{fmt_num(a)}</span>
                </div>
                <div class="pill-row">
                    <span>الجزء التخيلي :</span>
                    <span class="pill">{fmt_num(b)}</span>
                </div>
                <div class="pill-row">
                    <span>الطويلة |z| :</span>
                    <span class="pill">{modulus:.2f}</span>
                </div>
                <div class="hint-box">
                    {FOCUS_TEXT[focus]}
                </div>
                """)

            s1, s2 = st.columns(2)
            with s1:
                st.slider("x = الجزء الحقيقي a", -5.0, 5.0,
                          step=0.5, key="real_slider")
            with s2:
                st.slider("y = الجزء التخيلي b", -5.0, 5.0,
                          step=0.5, key="imag_slider")

            _, mid, _ = st.columns([1, 1, 1])
            with mid:
                st.button("🔄 إعادة التعيين", key="reset_point",
                          use_container_width=True, on_click=reset_point)

    with col_side:
        show_quiz_panel()
        show_score_panel()


# ==================================================
# الصفحة: التمثيل الشعاعي
# ==================================================

def show_vector():
    st.session_state.setdefault("vec_real", 3.0)
    st.session_state.setdefault("vec_imag", 2.0)

    a = st.session_state.vec_real
    b = st.session_state.vec_imag
    r = (a ** 2 + b ** 2) ** 0.5
    theta = np.degrees(np.arctan2(b, a)) % 360 if r > 0 else 0

    with st.container(key="panel_vector"):
        html("""
        <div class="panel-head">🚀 التمثيل الشعاعي</div>
        """)

        c_plot, c_info = st.columns([1.4, 1])

        with c_plot:
            fig = draw_vector(a, b)
            st.pyplot(fig)
            plt.close(fig)

        with c_info:
            html(f"""
            <div class="z-card">
                <div class="z-label">العدد المركب:</div>
                <div class="z-value">z = {fmt_complex(a, b)}</div>
            </div>
            <div class="pill-row">
                <span>طويلة الشعاع OM :</span>
                <span class="pill">{r:.2f}</span>
            </div>
            <div class="pill-row">
                <span>الزاوية θ :</span>
                <span class="pill">{theta:.0f}°</span>
            </div>
            <div class="hint-box">
                🎯 <b>M</b> نقطة متحركة، صورة العدد <b>z</b>.<br>
                🚀 <b>OM</b> شعاع يبدأ من المبدأ O وينتهي عند M،
                ولاحقته هي <b>z</b>.<br>
                📏 طويلة z هي طول الشعاع OM.<br>
                ✨ حرّك M وراقب كيف يتغير الشعاع!
            </div>
            """)

        s1, s2 = st.columns(2)
        with s1:
            st.slider("a = الجزء الحقيقي", -5.0, 5.0, step=0.5, key="vec_real")
        with s2:
            st.slider("b = الجزء التخيلي", -5.0, 5.0, step=0.5, key="vec_imag")

        _, mid, _ = st.columns([1, 1, 1])
        with mid:
            st.button("🔄 إعادة التعيين", key="reset_vec",
                      use_container_width=True, on_click=reset_vec)


# ==================================================
# الصفحة: مثال تطبيقي حول انعدام العدد المركب
# ==================================================

EXAMPLE_QUESTIONS = [
    {
        "q": "إذا كان x = 0، فما قيمة y؟",
        "opts": ["y = 1", "y = 0", "y = −1"],
        "ans": "y = 1",
        "explain": "نعوض x = 0 في x² + y − 1 = 0، فنجد y = 1."
    },
    {
        "q": "إذا كان x = −1، فما قيمة y؟",
        "opts": ["y = −1", "y = 0", "y = 1"],
        "ans": "y = 0",
        "explain": "نعوض x = −1 في x² + y − 1 = 0، فنجد y = 0."
    },
]


def choose_example_answer(i, opt):
    if i not in st.session_state.example_answers:
        st.session_state.example_answers[i] = opt


def retry_example_question(i):
    st.session_state.example_answers.pop(i, None)
    st.session_state.example_celebrated.discard(i)


def reset_example():
    st.session_state.example_answers = {}
    st.session_state.example_celebrated = set()


def show_example():

    st.markdown("""
    <div class="discover-header">
        🏆 تحدّي الأعداد المركبة
    </div>
    """, unsafe_allow_html=True)

    # عرض المثال
    html("""
    <div class="puzzle-card">
        <div style="font-size:24px;font-weight:900;">
            ✨ مثال تطبيقي
        </div>

        <div class="discover-equation">
            z = x² + x + i(x² + y − 1)
        </div>

        <div class="puzzle-question">
            أوجد قيمتي x و y حتى يكون:
        </div>

        <div class="discover-equation">
            z = 0
        </div>
    </div>
    """)

    # شرح الحل
    with st.expander("🔍 اكتشف خطوات الحل", expanded=True):
        html("""
        <div class="discover-info">
            <b>الخطوة الأولى: تفكيك العدد المركب</b>
            <br><br>
            انطلاقًا من العدد المركب:
            <div class="discover-equation">z = x² + x + i(x² + y − 1)</div>
            حاولي تحديد جزأيه من خلال السؤالين التاليين.
        </div>
        """)

        with st.form("example_real_part_form"):
            st.markdown("**السؤال الأول: ما هو الجزء الحقيقي Re(z)؟**")
            real_part_choice = st.radio(
                "اختاري العبارة الصحيحة:",
                ["x² + x", "x² + y − 1", "i(x² + y − 1)"],
                index=None,
                key="example_real_part_choice",
            )
            real_part_submit = st.form_submit_button(
                "تحقّق من الجزء الحقيقي", use_container_width=True
            )

        if real_part_submit:
            if real_part_choice == "x² + x":
                st.success("إجابة صحيحة! 🌟 الجزء الحقيقي هو x² + x.")
            elif real_part_choice is None:
                st.warning("اختاري إجابة أولًا.")
            else:
                st.error("ليست هذه الإجابة الصحيحة. حاولي من جديد.")

        st.divider()

        with st.form("example_imag_part_form"):
            st.markdown("**السؤال الثاني: ما هو الجزء التخيلي Im(z)؟**")
            imag_part_choice = st.radio(
                "اختاري العبارة الصحيحة:",
                ["x² + x", "x² + y − 1", "i(x² + y − 1)"],
                index=None,
                key="example_imag_part_choice",
            )
            imag_part_submit = st.form_submit_button(
                "تحقّق من الجزء التخيلي", use_container_width=True
            )

        if imag_part_submit:
            if imag_part_choice == "x² + y − 1":
                st.success("إجابة صحيحة! 🌟 الجزء التخيلي هو x² + y − 1، أي معامل i.")
            elif imag_part_choice is None:
                st.warning("اختاري إجابة أولًا.")
            else:
                st.error("ليست هذه الإجابة الصحيحة. حاولي من جديد.")

        html("""
        <div class="discover-info">
            <b>الخطوة الثانية: بما أن z = 0</b>
            <br>
            يجب أن يكون الجزء الحقيقي والجزء التخيلي مساويين للصفر.
            <div class="discover-equation">x² + x = 0</div>
            <div class="discover-equation">x² + y − 1 = 0</div>

            <b>الخطوة الثالثة: إيجاد قيم x</b>
            <div class="discover-equation">x(x + 1) = 0</div>
            إذن:
            <div class="discover-equation">x = 0 أو x = −1</div>
        </div>
        """)

    st.markdown("### 🧠 الآن دورك! أجب عن السؤالين")

    col1, col2 = st.columns(2, gap="large")

    for i, col in enumerate([col1, col2]):
        item = EXAMPLE_QUESTIONS[i]
        answers = st.session_state.example_answers
        answered = i in answers

        with col:
            with st.container(border=True):
                html(f"""
                <div class="panel-head">
                    ⭐ السؤال {i + 1}
                </div>
                <div class="quiz-q">
                    {item["q"]}
                </div>
                """)

                for j, opt in enumerate(item["opts"]):
                    label = opt

                    if answered:
                        if opt == item["ans"]:
                            label += "  ✅"
                        elif opt == answers[i]:
                            label += "  ❌"

                    st.button(
                        label,
                        key=f"example_{i}_{j}",
                        use_container_width=True,
                        disabled=answered,
                        on_click=choose_example_answer,
                        args=(i, opt)
                    )

                if answered:
                    if answers[i] == item["ans"]:

                        html("""
                        <div class="puzzle-feedback puzzle-success">
                            🎉 أحسنت! إجابة صحيحة!
                            <br>
                            ⭐ رائع، واصل التميز ⭐
                        </div>
                        """)

                        if i not in st.session_state.example_celebrated:
                            st.balloons()
                            st.session_state.example_celebrated.add(i)

                        st.info(item["explain"])

                    else:
                        html("""
                        <div class="puzzle-feedback puzzle-error">
                            💡 حاول مرة أخرى!
                            <br>
                            لا تستسلم، أنت قادر على الحل.
                        </div>
                        """)

                        st.button(
                            "🔄 إعادة المحاولة",
                            key=f"example_retry_{i}",
                            use_container_width=True,
                            on_click=retry_example_question,
                            args=(i,)
                        )

    # النتيجة النهائية
    answers = st.session_state.example_answers

    first_ok = answers.get(0) == EXAMPLE_QUESTIONS[0]["ans"]
    second_ok = answers.get(1) == EXAMPLE_QUESTIONS[1]["ans"]

    if first_ok and second_ok:

        st.balloons()

        html("""
        <div class="solution-card"
             style="margin-top:20px; padding:25px;">

            <div style="font-size:32px;">
                🏆🌟 أحسنت! لقد أكملت التحدي بنجاح 🌟🏆
            </div>

            <br>

            <b>مجموعة الحلول هي:</b>

            <div class="discover-equation">
                (x , y) = (0 , 1)
            </div>

            <div class="discover-equation">
                (x , y) = (−1 , 0)
            </div>

            <div style="font-size:23px;">
                🎉 ممتاز! أنت بطل الأعداد المركبة!
            </div>
        </div>
        """)

    st.button(
        "🔄 إعادة النشاط من البداية",
        key="example_reset",
        use_container_width=True,
        on_click=reset_example
    )

# ==================================================
# الصفحة: تساوي عددين مركبين
# ==================================================

EQ_CSS = """
<style>
@keyframes eqGlow {
0%,100% { box-shadow: 0 0 18px rgba(34,211,238,.35), 0 0 40px rgba(168,85,247,.25); }
50% { box-shadow: 0 0 30px rgba(244,114,182,.55), 0 0 60px rgba(34,211,238,.35); }
}
@keyframes eqSlide {
from { opacity: 0; transform: translateY(18px); }
to { opacity: 1; transform: translateY(0); }
}
@keyframes eqFloat {
0%,100% { transform: translateY(0); }
50% { transform: translateY(-6px); }
}
.eq-theorem, .eq-example {
direction: rtl;
text-align: center;
position: relative;
background: linear-gradient(145deg, #1a1466, #0f1650);
border: 3px solid #a855f7;
border-radius: 26px;
padding: 26px 26px 20px 26px;
margin-bottom: 22px;
animation: eqGlow 4s ease-in-out infinite;
}
.eq-badge {
position: absolute;
top: -20px;
right: 28px;
background: linear-gradient(90deg, #f9a8d4, #f0abfc);
color: #4a044e;
font-size: 22px;
font-weight: 900;
padding: 4px 26px;
border-radius: 999px;
box-shadow: 0 0 16px rgba(244,114,182,.7);
}
.eq-title { font-size: 32px; font-weight: 900; color: #f0abfc; margin-bottom: 6px; }
.eq-text { font-size: 21px; font-weight: 700; color: #e0e7ff; line-height: 2; }
.eq-note { font-size: 18px; font-weight: 600; color: #c4b5fd; margin-top: 8px; }
.eq-pair {
display: flex;
direction: ltr;
justify-content: center;
gap: 24px;
flex-wrap: wrap;
margin: 14px 0;
}
.eq-num {
direction: ltr;
unicode-bidi: isolate;
display: inline-block;
font-family: Georgia, serif !important;
font-style: italic;
font-size: 40px;
font-weight: 700;
color: #ffffff;
background: rgba(255,255,255,.07);
border: 2px solid rgba(255,255,255,.2);
border-radius: 18px;
padding: 10px 28px;
}
.eq-num.line { display: block; max-width: 680px; margin: 12px auto; font-size: 34px; }
.eq-re, .eq-im {
display: inline-block;
font-family: Georgia, serif !important;
border-radius: 12px;
padding: 0 12px;
margin: 0 3px;
}
.eq-re { color: #67e8f9; background: rgba(34,211,238,.15); border: 2px solid #22d3ee; }
.eq-im { color: #f9a8d4; background: rgba(244,114,182,.15); border: 2px solid #f472b6; }
.eq-cond {
display: flex;
direction: ltr;
justify-content: center;
align-items: center;
gap: 18px;
flex-wrap: wrap;
margin: 16px 0;
}
.eq-chip {
display: inline-block;
font-family: Georgia, serif !important;
font-style: italic;
font-size: 46px;
font-weight: 800;
border-radius: 20px;
padding: 6px 32px;
animation: eqFloat 3s ease-in-out infinite;
}
.eq-chip.eq-re, .eq-chip.eq-im { margin: 0; }
.eq-and { font-size: 28px; font-weight: 900; color: #fde047; }
.eq-step {
direction: rtl;
display: flex;
gap: 16px;
align-items: flex-start;
background: linear-gradient(135deg, #10053d, #17256d);
border: 2px solid #22d3ee;
border-radius: 18px;
padding: 14px 18px;
margin: 10px 0;
box-shadow: 0 0 15px #6366f1;
animation: eqSlide .6s ease both;
}
.eq-step-n {
flex: none;
width: 46px;
height: 46px;
border-radius: 50%;
background: linear-gradient(135deg, #f472b6, #c026d3);
color: #ffffff;
font-weight: 900;
font-size: 24px;
display: flex;
align-items: center;
justify-content: center;
box-shadow: 0 0 14px #f472b6;
}
.eq-step-body { flex: 1; text-align: right; }
.eq-step-txt { font-size: 20px; font-weight: 700; color: #e0e7ff; }
.eq-step-eq {
direction: ltr;
unicode-bidi: isolate;
text-align: center;
font-family: Georgia, serif !important;
font-style: italic;
font-size: 32px;
font-weight: 700;
color: #ffffff;
margin: 6px 0;
}
.eq-final {
direction: ltr;
display: flex;
justify-content: center;
align-items: center;
gap: 44px;
flex-wrap: wrap;
background: linear-gradient(135deg, #fde68a, #fbbf24);
color: #451a03;
border-radius: 24px;
padding: 18px;
margin: 16px 0;
font-family: Georgia, serif !important;
font-style: italic;
font-size: 46px;
font-weight: 900;
box-shadow: 0 0 34px rgba(251,191,36,.7);
animation: eqSlide .6s ease both, eqFloat 3s ease-in-out infinite;
}
.eq-check {
direction: rtl;
text-align: center;
background: linear-gradient(135deg, #064e3b, #059669);
border: 2px solid #34d399;
border-radius: 18px;
padding: 14px;
margin: 12px 0;
color: #ffffff;
font-size: 20px;
font-weight: 800;
animation: eqSlide .6s ease both;
}
.eq-check .eq-step-eq { font-size: 28px; }
.eqf {
display: inline-flex;
flex-direction: column;
vertical-align: middle;
text-align: center;
margin: 0 6px;
line-height: 1.25;
font-style: normal;
}
.eqn { border-bottom: 3px solid currentColor; padding: 0 8px; }
.eqd { padding: 0 8px; }
</style>
"""

EQ_A_OPTIONS = ["5/4", "3/2", "17/4"]
EQ_B_OPTIONS = ["9/2", "5/2", "1/3"]
EQ_A_ANS = "17/4"
EQ_B_ANS = "9/2"


def frac(n, d):
    return (f'<span class="eqf"><span class="eqn">{n}</span>'
            f'<span class="eqd">{d}</span></span>')


EQ_STEPS = [
    (1, f"بما أن {ltr('z = z′')} فإن الجزأين الحقيقيين متساويان، وكذلك الجزآن التخيليان:",
        ["2a − 3 = b + 1 …… (1)", "a + b − 1 = 3a − 2b + 4 …… (2)"]),
    (2, "من المعادلة (1) نجد:",
        ["b = 2a − 4"]),
    (3, "نبسّط المعادلة (2) ثم نعوّض b:",
        ["−2a + 3b = 5", "−2a + 3(2a − 4) = 5"]),
    (4, "نحلّ بالنسبة إلى a:",
        ["4a − 12 = 5", "4a = 17", f"a = {frac(17, 4)}"]),
    (5, f"نعوّض في {ltr('b = 2a − 4')}:",
        [f"b = 2 × {frac(17, 4)} − 4 = {frac(9, 2)}"]),
]


def eq_pick_a(opt):
    if st.session_state.eq_a is None:
        st.session_state.eq_a = opt


def eq_pick_b(opt):
    if st.session_state.eq_b is None:
        st.session_state.eq_b = opt


def eq_reset_quiz():
    st.session_state.eq_a = None
    st.session_state.eq_b = None
    st.session_state.eq_celebrated = False


def eq_next_step():
    st.session_state.eq_step = min(len(EQ_STEPS), st.session_state.eq_step + 1)


def eq_reset_steps():
    st.session_state.eq_step = 0


def show_equality():
    st.session_state.setdefault("eq_a", None)
    st.session_state.setdefault("eq_b", None)
    st.session_state.setdefault("eq_step", 0)
    st.session_state.setdefault("eq_celebrated", False)

    html(EQ_CSS)

    html('<div class="discover-header">⚖️ متى يتساوى عددان مركبان؟</div>')

    # ---------- الخاصية ----------
    html(f"""
    <div class="eq-theorem">
        <div class="eq-title">📐 خاصية التساوي</div>
        <div class="eq-text">ليكن z و z′ عددين مركبين حيث:</div>
        <div class="eq-pair">
            <div class="eq-num">z = <span class="eq-re">x</span> + i<span class="eq-im">y</span></div>
            <div class="eq-num">z′ = <span class="eq-re">x′</span> + i<span class="eq-im">y′</span></div>
        </div>
        <div class="eq-text">يكون z و z′ متساويين ({ltr('z = z′')}) إذا وفقط إذا كان:</div>
        <div class="eq-cond">
            <span class="eq-chip eq-re">x = x′</span>
            <span class="eq-and">و</span>
            <span class="eq-chip eq-im">y = y′</span>
        </div>
        <div class="eq-note">أي: الجزآن الحقيقيان متساويان، والجزآن التخيليان متساويان.</div>
    </div>
    """)

    # ---------- المثال ----------
    html(f"""
    <div class="eq-example">
        <div class="eq-badge">مثال</div>
        <div class="eq-text">ليكن العددان المركبان:</div>
        <div class="eq-num line">z = <span class="eq-re">(2a − 3)</span> + i<span class="eq-im">(a + b − 1)</span></div>
        <div class="eq-num line">z′ = <span class="eq-re">(b + 1)</span> + i<span class="eq-im">(3a − 2b + 4)</span></div>
        <div class="eq-text">☑️ أوجد قيمتي a و b حتى يكون {ltr('z = z′')}</div>
    </div>
    """)

    # ---------- التحدّي ----------
    a_ans = st.session_state.eq_a
    b_ans = st.session_state.eq_b

    with st.container(key="panel_quiz"):
        html('<div class="panel-head">🧠 تحدّي: اختر قيمتي a و b</div>')

        col_b, col_a = st.columns(2, gap="large")   # a على اليمين و b على اليسار

        with col_a:
            html('<div class="quiz-q">قيمة a هي :</div>')
            for j, opt in enumerate(EQ_A_OPTIONS):
                label = ltr(opt)
                if a_ans is not None:
                    if opt == EQ_A_ANS:
                        label += "  ✅"
                    elif opt == a_ans:
                        label += "  ❌"
                st.button(label, key=f"eq_a_{j}", use_container_width=True,
                          disabled=a_ans is not None,
                          on_click=eq_pick_a, args=(opt,))

        with col_b:
            html('<div class="quiz-q">قيمة b هي :</div>')
            for j, opt in enumerate(EQ_B_OPTIONS):
                label = ltr(opt)
                if b_ans is not None:
                    if opt == EQ_B_ANS:
                        label += "  ✅"
                    elif opt == b_ans:
                        label += "  ❌"
                st.button(label, key=f"eq_b_{j}", use_container_width=True,
                          disabled=b_ans is not None,
                          on_click=eq_pick_b, args=(opt,))

        if a_ans is not None and b_ans is not None:
            if a_ans == EQ_A_ANS and b_ans == EQ_B_ANS:
                html(f'<div class="puzzle-feedback puzzle-success">🎉 أحسنت! {ltr("a = 17/4")} و {ltr("b = 9/2")}<br>⭐ أنت بطل الأعداد المركبة ⭐</div>')
                if not st.session_state.eq_celebrated:
                    st.balloons()
                    st.session_state.eq_celebrated = True
            else:
                html('<div class="puzzle-feedback puzzle-error">💡 ليست الإجابة صحيحة تمامًا.<br>شاهد خطوات الحل بالأسفل ثم أعد المحاولة.</div>')
            st.button("🔄 إعادة المحاولة", key="eq_retry", use_container_width=True,
                      on_click=eq_reset_quiz)

    # ---------- الحل خطوة بخطوة ----------
    html('<div class="discover-header" style="font-size:28px;">✍️ الحل خطوة بخطوة</div>')

    step = st.session_state.eq_step

    if step == 0:
        html('<div class="discover-info">👆 اضغط على الزر بالأسفل لتظهر لك الخطوة الأولى من الحل.</div>')

    for n, txt, lines in EQ_STEPS[:step]:
        eqs = "".join(f'<div class="eq-step-eq">{line}</div>' for line in lines)
        html(f'<div class="eq-step"><div class="eq-step-n">{n}</div>'
             f'<div class="eq-step-body"><div class="eq-step-txt">{txt}</div>{eqs}</div></div>')

    if step == len(EQ_STEPS):
        html(f'<div class="eq-final"><span>a = {frac(17, 4)}</span>'
             f'<span>،</span><span>b = {frac(9, 2)}</span></div>')
        html(f"""
        <div class="eq-check">
            ✔ تحقّق: بتعويض القيمتين نجد
            <div class="eq-step-eq">Re(z) = Re(z′) = {frac(11, 2)}</div>
            <div class="eq-step-eq">Im(z) = Im(z′) = {frac(31, 4)}</div>
            إذن z = z′ ✅
        </div>
        """)

    c1, c2 = st.columns(2)
    with c1:
        st.button("🔍 أظهر الخطوة التالية", key="eq_next_step",
                  use_container_width=True,
                  disabled=step >= len(EQ_STEPS),
                  on_click=eq_next_step)
    with c2:
        st.button("🙈 إخفاء الحل", key="eq_hide_steps",
                  use_container_width=True,
                  disabled=step == 0,
                  on_click=eq_reset_steps)


# ==================================================
# الصفحة: نشاط 01 — ميلاد العدد i
# ==================================================

ACT_CSS = """
<style>
.act-hero{direction:rtl;text-align:center;border-radius:22px;padding:18px;margin-bottom:14px;
 background:linear-gradient(135deg,#2a1f86,#7c3aed 55%,#db2777);border:2px solid #f0abfc;
 box-shadow:0 0 26px rgba(192,38,211,.5);}
.act-hero .t{font-size:34px;font-weight:900;color:#fff;}
.act-hero .s{font-size:20px;font-weight:700;color:#fde68a;}
.act-sec{direction:rtl;text-align:right;font-size:26px;font-weight:900;color:#fff;margin:22px 0 10px;
 padding:10px 18px;border-radius:16px;background:linear-gradient(90deg,#1c2480,#2a1f86);border-right:8px solid #f472b6;}
.act-verdict{direction:rtl;text-align:center;border-radius:18px;padding:14px;font-size:22px;font-weight:800;color:#fff;margin:8px 0;}
.v-two{background:linear-gradient(135deg,#064e3b,#059669);border:2px solid #34d399;}
.v-one{background:linear-gradient(135deg,#78350f,#d97706);border:2px solid #fbbf24;}
.v-none{background:linear-gradient(135deg,#7f1d1d,#be123c);border:2px solid #fb7185;}
.act-i{direction:rtl;text-align:center;border-radius:24px;padding:20px;margin:10px 0;color:#fff;font-size:22px;font-weight:700;
 background:radial-gradient(circle,#4c1d95,#1e1b4b);border:2px solid #d8a8ff;animation:actglow 2s ease-in-out infinite alternate;}
.act-i .big{font-family:Georgia,serif!important;font-style:italic;font-size:64px;color:#f0abfc;text-shadow:0 0 24px #a855f7;direction:ltr;}
@keyframes actglow{from{box-shadow:0 0 12px #7c3aed}to{box-shadow:0 0 38px #d946ef}}
.act-badge{direction:rtl;text-align:center;border-radius:20px;padding:16px;font-size:24px;font-weight:900;color:#fff;
 background:linear-gradient(135deg,#14206b,#7c3aed);border:2px solid #fde68a;}
</style>
"""


def act_q(qid, q, opts, ans, hint, why):
    """سؤال اختيار من متعدد مع تغذية راجعة فورية (يمكن إعادة المحاولة)."""
    html(f'<div class="quiz-q">{q}</div>')
    c = st.radio(q, opts, index=None, key=f"act_{qid}", label_visibility="collapsed")
    if c is not None:
        if c == ans:
            html(f'<div class="puzzle-feedback puzzle-success">🎉 أحسنت!<br>{why}</div>')
        else:
            html(f'<div class="puzzle-feedback puzzle-error">💡 ليست صحيحة، حاول مجددًا.<br>{hint}</div>')


ACT_CSS2 = """
<style>
.act-text{direction:rtl;text-align:right;background:linear-gradient(160deg,#e8f6fb,#d6ecf7);border:3px solid #38bdf8;
 border-radius:20px;padding:0 0 12px;margin-bottom:10px;color:#0f172a;box-shadow:0 0 18px rgba(56,189,248,.45);overflow:hidden;}
.act-text .bar{background:#0ea5e9;color:#fff;font-size:24px;font-weight:900;padding:8px 22px;display:inline-block;border-radius:0 0 0 18px;}
.act-text .row{font-size:21px;font-weight:700;padding:6px 22px;line-height:1.9;}
.act-text .row.sub{padding-right:48px;}
.act-text .m{direction:ltr;unicode-bidi:isolate;font-family:Georgia,serif!important;font-style:italic;color:#be185d;}
.act-text .bul{display:flex;flex-wrap:wrap;gap:10px 28px;padding:4px 48px;}
.act-text .bul span{direction:ltr;unicode-bidi:isolate;font-family:Georgia,serif!important;font-style:italic;font-size:22px;font-weight:700;color:#1e1b4b;}
.act-think{direction:rtl;text-align:right;background:#312e81;border:2px dashed #a5b4fc;border-radius:16px;padding:10px 16px;
 margin:8px 0;font-size:20px;font-weight:700;color:#e0e7ff;}
.act-concl{direction:rtl;background:linear-gradient(135deg,#e9e5ff,#d9d3ff);border-radius:16px;padding:12px 18px;margin:8px 0;
 font-size:20px;font-weight:800;color:#1e1b4b;line-height:2;}
.act-concl .m{direction:ltr;unicode-bidi:isolate;font-family:Georgia,serif!important;font-style:italic;color:#db2777;}
</style>
"""


def act_sol(title, steps):
    """حلّ خطوة بخطوة داخل صندوق قابل للفتح."""
    with st.expander(f"👀 {title}"):
        for i, s in enumerate(steps, 1):
            html(f'<div class="eq-step-eq">{i}) {ltr(s)}</div>')


def act_think(txt):
    html(f'<div class="act-think">🤔 سؤال للتفكير: {txt}</div>')


def show_activity():
    html(ACT_CSS)
    html(ACT_CSS2)
    html("""
    <div class="act-hero">
        <div class="t">🕵️ نشاط 01: مهمّة المحقّق الرياضي</div>
        <div class="s">معادلة بسيطة x² = m … تُخفي سرًّا سيغيّر الرياضيات!</div>
    </div>""")

    # ================= نص النشاط =================
    html('<div class="act-sec">📄 نصّ النشاط 01</div>')
    html("""
    <div class="act-text">
        <div class="bar">نشاط 01</div>
        <div class="row"><span class="m">m</span> وسيط حقيقي، وليكن <span class="m">x² = m</span> معادلة من الدرجة الثانية.</div>
        <div class="row">① ناقش حسب قيم <span class="m">m</span> حلول المعادلة <span class="m">x² = m</span> في <span class="m">ℝ</span>.</div>
        <div class="row">② نضع الآن <span class="m">m = −1</span>، ونفرض أن للمعادلة حلًّا غير حقيقي «<span class="m">i</span>».</div>
        <div class="row sub">أ - ماذا يحقّق العدد <span class="m">i</span> ؟</div>
        <div class="row sub">ب - احسب وبسّط ما يلي :</div>
        <div class="bul">
            <span>❖ (2 + 4i) + (5 − 2i)</span>
            <span>❖ (−2 − i) − (3 + i)</span>
            <span>❖ (1 + i)(3 − i)</span>
            <span>❖ i⁰ , i¹ , i² , i³ , i⁴</span>
        </div>
    </div>""")

    html('<div class="act-sec">🎬 مناقشة النشاط: هيا نحلّها معًا!</div>')

    # ================= ① =================
    html('<div class="act-sec">① مناقشة حلول x² = m في ℝ</div>')
    html('<div class="discover-info">🎚️ حرّك m وراقب: <b>حلول المعادلة هي فواصل نقاط تقاطع</b> المنحنى y = x² مع المستقيم y = m.</div>')
    m = st.select_slider("قيمة m", options=list(range(-9, 10)), value=4, key="act_m")

    col_g, col_v = st.columns([1.4, 1], gap="medium")
    with col_g:
        xs = np.linspace(-4, 4, 400)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        fig.patch.set_facecolor("#f5f3ff"); ax.set_facecolor("#faf9ff")
        ax.plot(xs, xs ** 2, color="#7c3aed", lw=2.5, label=r"$y=x^2$")
        ax.axhline(m, color="#db2777", lw=2.5, label=rf"$y={m}$")
        if m > 0:
            r = float(np.sqrt(m))
            ax.scatter([-r, r], [m, m], s=130, color="#16a34a", zorder=5)
            ax.annotate(f"{-r:.2f}", (-r, m), (-r, m + 1.2), ha="center", color="#065f46", fontweight="bold")
            ax.annotate(f"{r:.2f}", (r, m), (r, m + 1.2), ha="center", color="#065f46", fontweight="bold")
        elif m == 0:
            ax.scatter([0], [0], s=130, color="#d97706", zorder=5)
        ax.set_xlim(-4, 4); ax.set_ylim(-10, 13); ax.grid(alpha=.3)
        ax.axvline(0, color="#475569", lw=1); ax.legend(loc="upper center")
        st.pyplot(fig); plt.close(fig)
    with col_v:
        if m > 0:
            html(f'<div class="act-verdict v-two">✅ m &gt; 0 : حلّان حقيقيان متمايزان<br>{ltr(f"x₁ = √{m} ≈ {np.sqrt(m):.2f}")}<br>{ltr(f"x₂ = −√{m} ≈ {-np.sqrt(m):.2f}")}</div>')
        elif m == 0:
            html(f'<div class="act-verdict v-one">☝️ m = 0 : حلّ وحيد (مضاعف)<br>{ltr("x = 0")}</div>')
        else:
            html('<div class="act-verdict v-none">🚫 m &lt; 0 : لا يوجد أيّ حلّ في ℝ<br>المستقيم لا يقطع المنحنى!</div>')
        act_think("لماذا يكون الحلّان متعاكسين دائمًا عندما m &gt; 0 ؟ (تلميح: (−x)² = x²)")

    act_q("q1", "🎯 أيّ قيمة لـ m تجعل المعادلة بلا حلّ حقيقي؟",
          [ltr("m = 25"), ltr("m = 0"), ltr("m = −4"), ltr("m = 1/4")], ltr("m = −4"),
          "تذكّر: مربع عدد حقيقي لا يكون سالبًا أبدًا.",
          "لأن مربع أي عدد حقيقي ≥ 0، فلا حلّ عندما m < 0.")
    act_q("q2", "🕵️ وجد المحقّق حلّين متعاكسين هما 3 و −3 . ما قيمة m؟",
          [ltr("m = 3"), ltr("m = −9"), ltr("m = 9"), ltr("m = 6")], ltr("m = 9"),
          "احسب مربع كل حلّ.", "3² = (−3)² = 9 ، إذن m = 9.")
    html(f"""
    <div class="act-concl">📌 الخلاصة:<br>
    • إذا كان <span class="m">m &gt; 0</span> : للمعادلة حلّان حقيقيان <span class="m">x₁ = √m</span> و <span class="m">x₂ = −√m</span>.<br>
    • إذا كان <span class="m">m = 0</span> : للمعادلة حلّ مضاعف <span class="m">x = 0</span>.<br>
    • إذا كان <span class="m">m &lt; 0</span> : ليس للمعادلة حلّ في <span class="m">ℝ</span>.</div>""")

    # ================= ② أ =================
    html('<div class="act-sec">②-أ ميلاد العدد i: ماذا لو m = −1 ؟</div>')
    html('<div class="discover-info">من الخلاصة: m = −1 &lt; 0 ⟹ لا حلّ حقيقي … لكن <b>لنفترض</b> وجود حلّ غير حقيقي نسمّيه «i». 🤯</div>')
    if st.toggle("✨ اكشف ميلاد العدد i", key="act_reveal"):
        html(f'<div class="act-i"><div class="big">i</div>العدد الجديد الذي يحقّق<br>{ltr("i² = −1")}</div>')
    act_think("هل i عدد حقيقي؟ فسّر إجابتك (تلميح: مربع الحقيقي ≥ 0).")
    act_q("q3", "🔮 أيّ تساوٍ يحقّقه العدد i؟",
          [ltr("i = −1"), ltr("i² = −1"), ltr("i² = 1"), ltr("i = 1")], ltr("i² = −1"),
          "i حلّ للمعادلة x² = −1.", "بما أن i حلّ لـ x² = −1 فإن i² = −1 .")

    # ================= ② ب =================
    html('<div class="act-sec">②-ب ورشة الحساب: بسّط كالمحترفين</div>')
    html('<div class="discover-info">عامل i كأنه رمز عادي (مثل x) لكن تذكّر دائمًا أن <b>i² = −1</b> ✍️</div>')
    html('<div class="act-sec" style="font-size:21px;">❖ المجموع</div>')
    act_q("q4", ltr("(2 + 4i) + (5 − 2i) = ؟"),
          [ltr("7 + 2i"), ltr("7 + 6i"), ltr("3 + 2i"), ltr("7 − 2i")], ltr("7 + 2i"),
          "اجمع الأجزاء الحقيقية معًا والتخيّلية معًا.", "(2+5) + (4−2)i = 7 + 2i")
    act_sol("الحلّ خطوة بخطوة", ["(2 + 4i) + (5 − 2i)", "= (2 + 5) + (4 − 2)i", "= 7 + 2i"])

    html('<div class="act-sec" style="font-size:21px;">❖ الفرق</div>')
    act_q("q5", ltr("(−2 − i) − (3 + i) = ؟"),
          [ltr("1 − 2i"), ltr("−5 − 2i"), ltr("−5"), ltr("−1 − 2i")], ltr("−5 − 2i"),
          "انتبه لإشارة الطرح أمام القوس!", "(−2−3) + (−1−1)i = −5 − 2i")
    act_sol("الحلّ خطوة بخطوة", ["(−2 − i) − (3 + i)", "= −2 − i − 3 − i", "= (−2 − 3) + (−1 − 1)i", "= −5 − 2i"])
    act_think("ما الخطأ الذي يؤدي إلى الجواب «1 − 2i» ؟")

    html('<div class="act-sec" style="font-size:21px;">❖ الجداء</div>')
    act_q("q6", ltr("(1 + i)(3 − i) = ؟"),
          [ltr("3 + i"), ltr("2 + 2i"), ltr("4 + 2i"), ltr("4 + 4i")], ltr("4 + 2i"),
          "انشر ثم عوّض i² = −1.", "3 − i + 3i − i² = 3 + 2i + 1 = 4 + 2i")
    act_sol("الحلّ خطوة بخطوة", ["(1 + i)(3 − i) = 3 − i + 3i − i²", "= 3 + 2i − (−1)", "= 3 + 2i + 1", "= 4 + 2i"])

    html('<div class="act-sec" style="font-size:21px;">❖ ساعة القوى: i⁰ ، i¹ ، i² ، i³ ، i⁴</div>')
    html('<div class="discover-info">كل ضرب في i يحرّك النقطة <b>ربع دورة</b> 🔄 … شاهد ماذا يحدث!</div>')
    n = st.slider("الأُسّ n", 0, 8, 1, key="act_n")
    pts = [("1", 0), ("i", 90), ("−1", 180), ("−i", 270)]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    fig.patch.set_facecolor("#f5f3ff"); ax.set_facecolor("#faf9ff")
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(t), np.sin(t), color="#c4b5fd", lw=2)
    for k, (lab, ang) in enumerate(pts):
        x, y = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        on = (n % 4 == k)
        ax.scatter([x], [y], s=900 if on else 350, color="#db2777" if on else "#7c3aed", zorder=5)
        ax.text(x, y, lab, ha="center", va="center", color="white", fontsize=15, fontweight="bold", zorder=6)
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(rf"$i^{{{n}}} = {pts[n % 4][0].replace('−', '-')}$", fontsize=20, color="#1e1b4b")
    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        st.pyplot(fig)
    plt.close(fig)
    if n > 4:
        html('<div class="puzzle-feedback puzzle-success">🔁 لاحظ: القيم تتكرّر كل 4 خطوات!</div>')
    act_q("q7", ltr("i³ = i · i² = ؟"),
          [ltr("i"), ltr("−i"), ltr("−1"), ltr("1")], ltr("−i"),
          "عوّض i² = −1.", "i³ = i · (−1) = −i")
    act_q("q8", ltr("i⁴ = (i²)(i²) = ؟"),
          [ltr("−1"), ltr("1"), ltr("i"), ltr("−i")], ltr("1"),
          "(−1) × (−1) = ؟", "i⁴ = (−1)(−1) = 1")
    act_sol("الحلّ خطوة بخطوة", ["i⁰ = 1 ، i¹ = i", "i² = −1", "i³ = i · i² = −i", "i⁴ = i² · i² = 1"])
    act_think("بعد ملاحظة الساعة: كم تتوقّع قيمة i⁵ ؟ و i⁸ ؟ (جرّب الشريط!)")

    # ================= الحصيلة =================
    ids = {"q1": "m = −4", "q2": "m = 9", "q3": "i² = −1", "q4": "7 + 2i",
           "q5": "−5 − 2i", "q6": "4 + 2i", "q7": "−i", "q8": "1"}
    score = sum(st.session_state.get(f"act_{k}") == ltr(v) for k, v in ids.items())
    html('<div class="act-sec">🏅 شارة المحقّق</div>')
    html(f'<div class="act-badge">نتيجتك: {score} / {len(ids)}</div>')
    if score == len(ids) and not st.session_state.get("act_celebrated"):
        st.balloons()
        st.session_state.act_celebrated = True
    st.caption("📝 تنبيه: ناتج (−2 − i) − (3 + i) هو −5 − 2i (في الكراس كُتب 1 − 2i، تحقّق من الإشارة).")


# ==================================================
# السبورة البيضاء (في كل شريحة)
# ==================================================

WHITEBOARD_HTML = """
<style>
  * { box-sizing: border-box; font-family: 'Cairo', Tahoma, sans-serif; }
  body { margin: 0; background: transparent; }
  .wb-tools {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    direction: rtl; padding: 8px 10px; margin-bottom: 8px;
    background: #1e2a78; border: 1px solid #5b6cff; border-radius: 14px;
    color: #fff; font-size: 14px; font-weight: 700;
  }
  .wb-tools button {
    border: 1px solid #f0abfc; background: linear-gradient(90deg,#f472b6,#c026d3);
    color: #fff; border-radius: 10px; padding: 5px 12px; cursor: pointer;
    font-weight: 700; font-size: 14px;
  }
  .wb-tools button.active { outline: 3px solid #fde68a; }
  .wb-color {
    width: 26px; height: 26px; border-radius: 50%; border: 2px solid #fff;
    cursor: pointer; padding: 0;
  }
  .wb-color.active { outline: 3px solid #fde68a; }
  .wb-tools input[type=range] { width: 90px; }
  #board {
    display: block; width: 100%; height: __HEIGHT__px; background: #ffffff;
    border: 3px solid #7c5cff; border-radius: 16px; touch-action: none;
    cursor: crosshair;
  }
</style>

<div class="wb-tools">
  <span>✏️ القلم:</span>
  <button class="wb-color active" data-c="#111827" style="background:#111827"></button>
  <button class="wb-color" data-c="#2563eb" style="background:#2563eb"></button>
  <button class="wb-color" data-c="#dc2626" style="background:#dc2626"></button>
  <button class="wb-color" data-c="#16a34a" style="background:#16a34a"></button>
  <span>السمك</span>
  <input type="range" id="size" min="1" max="20" value="3">
  <button id="eraser">🧽 ممحاة</button>
  <button id="undo">↩️ تراجع</button>
  <button id="clear">🗑️ مسح الكل</button>
  <button id="save">💾 حفظ صورة</button>
</div>
<canvas id="board"></canvas>

<script>
(function () {
  const KEY = "wb_" + "__KEY__";
  const H = __HEIGHT__;
  const cv = document.getElementById("board");
  const ctx = cv.getContext("2d");
  let color = "#111827", size = 3, erasing = false, drawing = false;
  let last = null, history = [];
  const dpr = window.devicePixelRatio || 1;

  function fillWhite() {
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.restore();
  }

  function setup(keepData) {
    const w = cv.clientWidth || 800;
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    fillWhite();
    if (keepData) {
      const img = new Image();
      img.onload = () => { ctx.drawImage(img, 0, 0, w, H); };
      img.src = keepData;
    }
  }

  function persist() {
    try { localStorage.setItem(KEY, cv.toDataURL("image/png")); } catch (e) {}
  }
  function snapshot() {
    try {
      history.push(cv.toDataURL("image/png"));
      if (history.length > 30) history.shift();
    } catch (e) {}
  }

  let saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  setup(saved);

  function pos(e) {
    const r = cv.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }

  cv.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    cv.setPointerCapture(e.pointerId);
    snapshot();
    drawing = true;
    last = pos(e);
    draw(last, last, e);
  });
  cv.addEventListener("pointermove", (e) => {
    if (!drawing) return;
    const p = pos(e);
    draw(last, p, e);
    last = p;
  });
  function stop() {
    if (!drawing) return;
    drawing = false;
    persist();
  }
  cv.addEventListener("pointerup", stop);
  cv.addEventListener("pointercancel", stop);
  cv.addEventListener("pointerleave", stop);

  function draw(a, b, e) {
    const pressure = (e.pointerType === "pen" && e.pressure > 0) ? e.pressure * 2 : 1;
    ctx.strokeStyle = erasing ? "#ffffff" : color;
    ctx.lineWidth = (erasing ? size * 4 : size) * pressure;
    ctx.beginPath();
    ctx.moveTo(a.x, a.y);
    ctx.lineTo(b.x + 0.01, b.y + 0.01);
    ctx.stroke();
  }

  document.querySelectorAll(".wb-color").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll(".wb-color").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      color = btn.dataset.c;
      erasing = false;
      document.getElementById("eraser").classList.remove("active");
    };
  });
  document.getElementById("size").oninput = (e) => { size = +e.target.value; };
  document.getElementById("eraser").onclick = (e) => {
    erasing = !erasing;
    e.target.classList.toggle("active", erasing);
  };
  document.getElementById("undo").onclick = () => {
    const prev = history.pop();
    if (!prev) return;
    const img = new Image();
    img.onload = () => {
      fillWhite();
      ctx.drawImage(img, 0, 0, cv.clientWidth, H);
      persist();
    };
    img.src = prev;
  };
  document.getElementById("clear").onclick = () => {
    snapshot();
    fillWhite();
    persist();
  };
  document.getElementById("save").onclick = () => {
    const a = document.createElement("a");
    a.href = cv.toDataURL("image/png");
    a.download = "whiteboard_" + "__KEY__" + ".png";
    a.click();
  };

  let lastW = cv.clientWidth;
  window.addEventListener("resize", () => {
    if (cv.clientWidth === lastW) return;
    lastW = cv.clientWidth;
    let data = null;
    try { data = cv.toDataURL("image/png"); } catch (e) {}
    setup(data);
  });
})();
</script>
"""


def show_whiteboard(page_key, height=320):
    """سبورة بيضاء صغيرة للكتابة بالقلم (ماوس / لمس / قلم رقمي).
    لكل شريحة سبورة خاصة بها، ويُحفظ ما كُتب فيها عند التنقل بين الشرائح."""
    with st.expander("🖍️ السبورة — اكتب هنا بالقلم", expanded=True):
        components.html(
            WHITEBOARD_HTML.replace("__KEY__", page_key)
                           .replace("__HEIGHT__", str(height)),
            height=height + 80,
        )


# ==================================================
# شريط التنقل السفلي
# ==================================================

def show_bottom_nav():
    idx = KEYS.index(st.session_state.page)

    c1, c2, c3 = st.columns([1, 1, 1])

    with c1:
        st.button(
            "⬅️ السابق",
            key="nav_prev",
            use_container_width=True,
            disabled=idx == 0,
            on_click=step_page,
            args=(-1,),
        )

    with c2:
        dots = "".join(
            f'<span class="dot{" on" if i == idx else ""}"></span>'
            for i in range(len(KEYS))
        )
        html(f'<div class="dots">{dots}</div>')

    with c3:
        st.button(
            "التالي ➡️",
            key="nav_next",
            use_container_width=True,
            disabled=idx == len(KEYS) - 1,
            on_click=step_page,
            args=(1,),
        )


# ==================================================
# التشغيل
# ==================================================

show_sidebar()
show_header()

page = st.session_state.page

if page == "home":
    show_home()
elif page == "puzzle":
    show_puzzle()
elif page == "activity":
    show_activity()
elif page == "history":
    show_history()
elif page == "discover":
    show_discovery()
elif page == "algebraic":
    show_algebraic()
elif page == "special":
    show_special_numbers()
elif page == "example":
    show_example()
elif page == "equal":
    show_equality()
elif page == "plane":
    show_plane()
elif page == "vector":
    show_vector()
elif page == "signs":
    show_sign_language()

st.write("")
show_whiteboard(page)
show_bottom_nav()