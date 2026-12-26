import os
import re
import uuid
import hashlib
import secrets
import sqlite3
from io import BytesIO
from urllib.parse import quote

import qrcode
import streamlit as st

# =========================================================
# JDCOEM MARKETPLACE — ADVANCED ALL-IN-ONE VERSION
# =========================================================
# Included:
# - Any-email account registration + secure password hashing
# - Animated modern UI
# - Home hero + stats + categories + featured/latest products
# - Search, category/condition/price filters + sorting
# - Product details + views + favorites + cart + Buy Now
# - Seller-specific UPI QR
# - Orders + seller order management + status tracking
# - Seller ratings/reviews
# - Buyer/seller messaging
# - Notifications
# - Seller analytics
# - Admin dashboard (configure ADMIN_EMAILS below)
# - Product reporting / moderation
# - Profile page
# =========================================================

st.set_page_config(
    page_title="JDCOEM Marketplace",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- CONFIG ----------------
DB_FILE = "marketplace.db"
IMAGE_DIR = "product_images"
MIN_PASSWORD_LENGTH = 6
PAYMENT_NUMBER = "9673184090"
CURRENCY = "₹"

# Add your admin email here after creating that account.
# Example: ADMIN_EMAILS = {"your-email@gmail.com"}
ADMIN_EMAILS = {"admin@jdcoem.local"}

CATEGORIES = [
    "Notes & Books",
    "Electronics",
    "Calculators",
    "Accessories",
    "College Essentials",
    "Hostel Items",
    "Other",
]
CONDITIONS = ["New", "Like New", "Good", "Used", "Needs Repair"]
ORDER_STATUSES = ["Placed", "Confirmed", "Ready for Pickup", "Completed", "Cancelled"]

os.makedirs(IMAGE_DIR, exist_ok=True)

# ---------------- MODERN UI ----------------
st.html("""
<style>
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
@keyframes floatGlow {
  0%,100% { transform: translate3d(0,0,0) scale(1); }
  50% { transform: translate3d(0,-24px,0) scale(1.06); }
}
@keyframes pulseSoft {
  0%,100% { opacity:.35; }
  50% { opacity:.75; }
}
@keyframes shine {
  0% { background-position:-200% center; }
  100% { background-position:200% center; }
}

.stApp {
  background:
    radial-gradient(circle at 8% 12%, rgba(99,102,241,.16), transparent 27%),
    radial-gradient(circle at 92% 18%, rgba(14,165,233,.14), transparent 28%),
    radial-gradient(circle at 50% 100%, rgba(168,85,247,.12), transparent 35%),
    linear-gradient(135deg,#f8fbff 0%,#eef4ff 48%,#faf7ff 100%);
  background-size:180% 180%;
  animation:gradientShift 18s ease infinite;
}
.stApp::before,.stApp::after {
  content:"";
  position:fixed;
  width:300px;height:300px;border-radius:50%;
  pointer-events:none;filter:blur(70px);z-index:0;
  animation:floatGlow 9s ease-in-out infinite;
}
.stApp::before { top:10%;left:-100px;background:rgba(99,102,241,.17); }
.stApp::after { right:-100px;bottom:8%;background:rgba(14,165,233,.15);animation-delay:-4s; }
[data-testid="stAppViewContainer"] { position:relative;z-index:1; }
.block-container { padding-top:1.7rem;padding-bottom:3rem; }

section[data-testid="stSidebar"] {
  background:linear-gradient(180deg,rgba(248,250,252,.97),rgba(238,244,255,.96));
  border-right:1px solid rgba(79,70,229,.12);
}

.block-container h1 {
  background:linear-gradient(90deg,#172554,#4f46e5,#0369a1,#172554);
  background-size:250% auto;
  -webkit-background-clip:text;background-clip:text;
  -webkit-text-fill-color:transparent;
  animation:gradientShift 7s ease infinite;
}

.stTextInput input,.stNumberInput input,.stTextArea textarea,
.stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div {
  border-radius:13px !important;
  border:1px solid rgba(79,70,229,.14) !important;
  background:rgba(255,255,255,.82) !important;
  transition:.2s ease !important;
}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus {
  border-color:rgba(79,70,229,.55) !important;
  box-shadow:0 0 0 3px rgba(79,70,229,.10) !important;
}
.stButton > button {
  border-radius:13px !important;
  border:1px solid rgba(79,70,229,.16) !important;
  transition:transform .18s ease,box-shadow .18s ease !important;
}
.stButton > button:hover { transform:translateY(-2px);box-shadow:0 9px 24px rgba(30,41,59,.13); }
[data-testid="stImage"] img { border-radius:17px;transition:.25s ease; }
[data-testid="stImage"] img:hover { transform:translateY(-3px) scale(1.012);box-shadow:0 14px 32px rgba(30,41,59,.15); }
hr { border-color:rgba(79,70,229,.10) !important; }

.hero {
  padding:2.1rem 2rem;
  border-radius:28px;
  background:linear-gradient(120deg,rgba(30,41,59,.97),rgba(67,56,202,.94),rgba(3,105,161,.94));
  background-size:200% 200%;
  animation:gradientShift 9s ease infinite;
  box-shadow:0 22px 55px rgba(30,41,59,.20);
  color:white;
  margin-bottom:1.2rem;
  position:relative;overflow:hidden;
}
.hero:after {
  content:"";position:absolute;inset:-40%;
  background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.12) 50%,transparent 65%);
  animation:shine 6s linear infinite;
}
.hero h1,.hero h2,.hero p { color:white !important;-webkit-text-fill-color:white !important;position:relative;z-index:1; }
.hero .tag { display:inline-block;padding:.38rem .75rem;border-radius:999px;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.18);font-size:.85rem; }

.stat-card,.category-card {
  background:rgba(255,255,255,.72);
  border:1px solid rgba(79,70,229,.10);
  border-radius:20px;padding:1rem 1.1rem;
  box-shadow:0 10px 30px rgba(30,41,59,.06);
  transition:.2s ease;
}
.stat-card:hover,.category-card:hover { transform:translateY(-3px);box-shadow:0 16px 35px rgba(30,41,59,.10); }
.stat-number { font-size:1.65rem;font-weight:800; }
.category-card { text-align:center;cursor:default; }
.category-icon { font-size:2rem; }
.product-card { background:rgba(255,255,255,.72);border:1px solid rgba(79,70,229,.10);border-radius:20px;padding:.75rem;box-shadow:0 10px 28px rgba(30,41,59,.06); }
.badge { display:inline-block;padding:.25rem .55rem;border-radius:999px;background:rgba(79,70,229,.08);font-size:.78rem; }

@media (prefers-reduced-motion: reduce) {
  *,*::before,*::after { animation-duration:.01ms !important;animation-iteration-count:1 !important;transition-duration:.01ms !important;scroll-behavior:auto !important; }
}
</style>
""")

# ---------------- DATABASE ----------------
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cur = conn.cursor()


def table_columns(table):
    return [r[1] for r in cur.execute(f"PRAGMA table_info({table})").fetchall()]


def ensure_column(table, column, definition):
    if column not in table_columns(table):
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_name TEXT NOT NULL,
    seller_email TEXT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    condition TEXT NOT NULL,
    description TEXT,
    contact TEXT NOT NULL,
    image TEXT,
    seller_upi TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
ensure_column("products", "seller_upi", "TEXT")
ensure_column("products", "views", "INTEGER NOT NULL DEFAULT 0")
ensure_column("products", "active", "INTEGER NOT NULL DEFAULT 1")

cur.execute("""
CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    UNIQUE(user_email, product_id)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS cart (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    UNIQUE(user_email, product_id)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    product_title TEXT NOT NULL,
    seller_name TEXT NOT NULL,
    amount REAL NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    buyer_name TEXT NOT NULL,
    buyer_phone TEXT NOT NULL,
    buyer_address TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'Pending',
    order_status TEXT NOT NULL DEFAULT 'Placed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS user_accounts (
    email TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
ensure_column("user_accounts", "display_name", "TEXT")
ensure_column("user_accounts", "phone", "TEXT")
ensure_column("user_accounts", "college", "TEXT")

cur.execute("""
CREATE TABLE IF NOT EXISTS seller_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL UNIQUE,
    product_id INTEGER NOT NULL,
    seller_email TEXT NOT NULL,
    buyer_email TEXT NOT NULL,
    rating INTEGER NOT NULL,
    review TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_email TEXT NOT NULL,
    receiver_email TEXT NOT NULL,
    product_id INTEGER,
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    reporter_email TEXT NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

# ---------------- AUTH ----------------
def valid_email(email):
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email.strip().lower()))


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + ":" + digest.hex()


def verify_password(password, stored):
    try:
        salt_hex, hash_hex = stored.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
        return secrets.compare_digest(digest.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def user_exists(email):
    cur.execute("SELECT 1 FROM user_accounts WHERE lower(email)=?", (email.strip().lower(),))
    return cur.fetchone() is not None


def register_user(email, password):
    cur.execute(
        "INSERT INTO user_accounts(email,password_hash,display_name) VALUES(?,?,?)",
        (email.strip().lower(), hash_password(password), email.split("@")[0].title())
    )
    conn.commit()


def authenticate(email, password):
    cur.execute("SELECT password_hash FROM user_accounts WHERE lower(email)=?", (email.strip().lower(),))
    row = cur.fetchone()
    return bool(row and verify_password(password, row[0]))


def is_admin(email):
    return email.strip().lower() in {e.lower() for e in ADMIN_EMAILS}

# ---------------- LOCAL AI-STYLE SHOPPING ASSISTANT ----------------
# Runs fully inside the app using the local marketplace database.
# No OpenAI package, API key, external AI service, or billing is required.

LOCAL_STOPWORDS = {
    "the", "and", "for", "with", "from", "this", "that", "what", "which", "please",
    "mujhe", "mujko", "mere", "mera", "meri", "ke", "ki", "ka", "hai", "hain", "kya",
    "chahiye", "chahta", "chahti", "andar", "liye", "wali", "wala", "kuch", "batao",
    "dikhao", "dekhna", "suggest", "suggestion", "bhai", "hai", "me", "main", "mai",
    "mala", "mala", "maza", "pahije", "ahe", "aahe", "kay", "kahi", "dya", "dakhva",
    "साठी", "मला", "माझ्या", "माझे", "काय", "पाहिजे", "दाखवा", "मध्ये", "आहे", "आहेत",
    "और", "या", "से", "तक", "रुपये", "रुपयों", "में", "मुझे", "चाहिए", "दिखाओ",
}

CATEGORY_KEYWORDS = {
    "Notes & Books": [
        "book", "books", "notes", "note", "textbook", "guide", "question bank", "notebook",
        "किताब", "बुक", "नोट्स", "पुस्तक", "वही", "पुस्तके", "नोटबुक"
    ],
    "Electronics": [
        "laptop", "keyboard", "mouse", "pendrive", "usb", "charger", "earphone", "earbuds",
        "headphone", "monitor", "electronics", "ssd", "hard disk", "cable", "hub",
        "इलेक्ट्रॉनिक्स", "कीबोर्ड", "माउस", "चार्जर", "हेडफोन"
    ],
    "Calculators": [
        "calculator", "scientific calculator", "casio", "कैलकुलेटर", "कॅल्क्युलेटर"
    ],
    "Accessories": [
        "bag", "bottle", "watch", "cover", "stand", "accessory", "accessories", "cable",
        "lamp", "wallet", "बॅग", "बॅग", "बाटली", "अॅक्सेसरी"
    ],
    "College Essentials": [
        "id card", "id-card", "stationery", "pen", "pencil", "file", "geometry", "college",
        "college essential", "स्टेशनरी", "पेन", "फाइल", "कॉलेज"
    ],
    "Hostel Items": [
        "mattress", "bucket", "mug", "bedsheet", "pillow", "hostel", "room", "table",
        "chair", "extension board", "होस्टेल", "रूम", "तकिया", "चादर"
    ],
}

PURPOSE_KEYWORDS = {
    "coding": ["coding", "programming", "developer", "development", "code", "coding setup", "प्रोग्रामिंग", "कोडिंग"],
    "study": ["study", "studying", "exam", "semester", "notes", "revision", "पढ़ाई", "अभ्यास", "स्टडी", "एग्जाम"],
    "electronics": ["electronics", "gadget", "device", "keyboard", "mouse", "charger", "इलेक्ट्रॉनिक्स"],
    "hostel": ["hostel", "room", "mess", "hostel life", "होस्टेल", "रूम"],
    "college": ["college", "campus", "class", "lecture", "college work", "कॉलेज", "कॅम्पस"],
}

CONDITION_ALIASES = {
    "New": ["new", "brand new", "नया", "नवीन"],
    "Like New": ["like new", "almost new", "जैसा नया", "नवीनसारखे"],
    "Good": ["good", "अच्छा", "चांगले"],
    "Used": ["used", "second hand", "second-hand", "पुराना", "जुना", "सेकंड हैंड"],
    "Needs Repair": ["repair", "needs repair", "खराब", "दुरुस्ती"],
}


def local_normalize(text):
    text = (text or "").lower().replace("₹", " rs ").replace(",", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_chat_language(text):
    """Lightweight language/style detection for local replies."""
    raw = text or ""
    low = raw.lower()
    if re.search(r"[\u0900-\u097f]", raw):
        # Marathi/Hindi are both Devanagari, so use a few strong Marathi markers.
        marathi_markers = ["मला", "माझ", "पाहिजे", "द्या", "दाखवा", "काय", "मध्ये", "आहे"]
        if any(x in raw for x in marathi_markers):
            return "marathi"
        return "hindi"
    if any(x in low for x in ["bhai", "mujhe", "mere", "ke andar", "dikhao", "chahiye", "batao"]):
        return "hinglish"
    return "english"


def extract_budget(text):
    low = local_normalize(text)
    # Prefer numbers attached to currency or budget language.
    patterns = [
        r"(?:₹|rs\.?|inr)\s*([0-9]+(?:\.[0-9]+)?)",
        r"([0-9]+(?:\.[0-9]+)?)\s*(?:₹|rs\.?|inr)",
        r"(?:under|below|within|max(?:imum)?|budget|upto|up to|andar|tak|तक|के अंदर|की आत|पर्यंत)\s*(?:rs\.?|inr|₹)?\s*([0-9]+(?:\.[0-9]+)?)",
    ]
    for pattern in patterns:
        m = re.search(pattern, low, flags=re.IGNORECASE)
        if m:
            try:
                value = float(m.group(1))
                if 50 <= value <= 500000:
                    return value
            except ValueError:
                pass
    return None


def detect_categories(text):
    low = local_normalize(text)
    found = []
    for category, words in CATEGORY_KEYWORDS.items():
        if any(w in low for w in words):
            found.append(category)
    return found


def detect_purposes(text):
    low = local_normalize(text)
    found = []
    for purpose, words in PURPOSE_KEYWORDS.items():
        if any(w in low for w in words):
            found.append(purpose)
    return found


def detect_condition(text):
    low = local_normalize(text)
    for condition, aliases in CONDITION_ALIASES.items():
        if any(alias in low for alias in aliases):
            return condition
    return None


def query_terms(text):
    low = local_normalize(text)
    # Keep useful Latin words and Devanagari chunks; this is only used for matching titles/descriptions.
    tokens = re.findall(r"[a-z0-9][a-z0-9+.-]*|[\u0900-\u097f]+", low)
    return [t for t in tokens if len(t) > 2 and t not in LOCAL_STOPWORDS]


def product_search_rows():
    return [r for r in get_products() if r[13] == 1]


def score_local_product(product, text, budget=None, categories=None, purposes=None, condition=None):
    pid,seller,seller_email,title,category,price,prod_condition,description,contact,image,seller_upi,created,views,active = product
    haystack = local_normalize(f"{title} {category} {description or ''}")
    terms = query_terms(text)
    score = 0.0

    if budget is not None:
        if float(price) <= budget:
            score += 50 + max(0, 20 - (budget - float(price)) / max(budget, 1) * 20)
        else:
            over = float(price) - budget
            score -= min(35, over / max(budget, 1) * 35)

    if categories and category in categories:
        score += 45

    if condition and prod_condition == condition:
        score += 22

    # Purpose-to-category mapping
    if purposes:
        if "coding" in purposes and category in {"Electronics", "Notes & Books", "Accessories"}:
            score += 12
        if "study" in purposes and category in {"Notes & Books", "Calculators", "College Essentials"}:
            score += 16
        if "electronics" in purposes and category == "Electronics":
            score += 18
        if "hostel" in purposes and category == "Hostel Items":
            score += 18
        if "college" in purposes and category in {"College Essentials", "Notes & Books", "Accessories"}:
            score += 10

    for term in terms:
        if term in haystack:
            score += 12
            if term in local_normalize(title):
                score += 8

    # Small freshness/popularity signals without overriding explicit intent.
    score += min(float(views or 0) / 100, 5)
    return score


def local_recommend_products(user_message, max_results=6):
    """Recommend only active products that are present in marketplace.db."""
    budget = extract_budget(user_message)
    categories = detect_categories(user_message)
    purposes = detect_purposes(user_message)
    condition = detect_condition(user_message)
    products = product_search_rows()

    scored = []
    for product in products:
        score = score_local_product(product, user_message, budget, categories, purposes, condition)
        scored.append((score, product))
    scored.sort(key=lambda x: (x[0], -(x[1][0])), reverse=True)

    selected = []
    for score, product in scored:
        # For an explicit budget, don't show over-budget products when enough matches exist.
        if budget is not None and float(product[5]) <= budget:
            selected.append(product)
        elif budget is None and score >= 8:
            selected.append(product)
        if len(selected) >= max_results:
            break

    # If intent is clear but no scored matches, show a few active products rather than saying the market is empty.
    if not selected and products:
        if budget is not None:
            under = [p for p in products if float(p[5]) <= budget]
            if under:
                selected = sorted(under, key=lambda p: float(p[5]))[:max_results]
        if not selected:
            selected = products[:max_results]

    return selected, {
        "budget": budget,
        "categories": categories,
        "purposes": purposes,
        "condition": condition,
    }


def local_assistant_reply(user_message):
    language = detect_chat_language(user_message)
    recommendations, info = local_recommend_products(user_message)
    budget = info["budget"]
    categories = info["categories"]
    purposes = info["purposes"]
    condition = info["condition"]

    if not recommendations:
        if language == "marathi":
            return "सध्या marketplace वर active products उपलब्ध नाहीत. आधी एखादे product list करा, मग मी त्यातून suggestion देईन.", []
        if language == "hindi":
            return "अभी marketplace पर कोई active product उपलब्ध नहीं है। कोई product list होने के बाद मैं उसी में से suggestion दूँगा।", []
        if language == "hinglish":
            return "Abhi marketplace me active products nahi hain. Koi product list hoga to main usi me se suggestion dunga.", []
        return "There are no active products listed right now. Once products are listed, I can recommend from the marketplace inventory.", []

    def product_lines(style):
        lines = []
        for p in recommendations[:5]:
            pid,seller,seller_email,title,category,price,prod_condition,description,contact,image,seller_upi,created,views,active = p
            rating,count = seller_rating(seller_email or "")
            rate = f"⭐ {rating}" if count else "⭐ New seller"
            lines.append(f"• **{title}** — {CURRENCY}{price:,.0f} • {category} • {prod_condition} • {rate}")
        return "\n".join(lines)

    if language == "marathi":
        intro = "तुमच्या requirement नुसार marketplace मधून हे products सापडले:"
        if budget is not None:
            intro = f"₹{budget:,.0f} पर्यंतच्या budget नुसार marketplace मधून हे options सापडले:"
        if condition:
            intro += f" Condition: **{condition}**."
        tail = "खाली product cards मध्ये details पाहू शकता. अजून specific suggestion हवे असेल तर budget आणि purpose लिहा."
    elif language == "hindi":
        intro = "आपकी requirement के हिसाब से marketplace में ये products मिले:"
        if budget is not None:
            intro = f"₹{budget:,.0f} तक के budget में marketplace पर ये options मिले:"
        if condition:
            intro += f" Condition: **{condition}**."
        tail = "नीचे product cards में details देख सकते हो। और specific suggestion चाहिए तो budget और purpose बताओ।"
    elif language == "hinglish":
        intro = "Tumhari requirement ke according marketplace me ye products mile:"
        if budget is not None:
            intro = f"₹{budget:,.0f} ke andar marketplace me ye options mile:"
        if condition:
            intro += f" Condition: **{condition}**."
        tail = "Neeche product cards me details dekh sakte ho. Aur exact suggestion ke liye budget + purpose bata dena."
    else:
        intro = "Based on your requirement, I found these products in the marketplace:"
        if budget is not None:
            intro = f"Within your ₹{budget:,.0f} budget, these marketplace options are available:"
        if condition:
            intro += f" Condition: **{condition}**."
        tail = "You can open the product cards below for details. For a more specific recommendation, tell me your budget and purpose."

    reply = intro + "\n\n" + product_lines(language) + "\n\n" + tail
    return reply, [p[0] for p in recommendations]


def render_ai_recommendations(product_ids):
    if not product_ids:
        return
    st.markdown("### 🛍️ Recommended for you")
    recommended = []
    for pid in product_ids:
        product = get_product(pid)
        if product and product[13] == 1:
            recommended.append(product)
    if not recommended:
        return
    cols = st.columns(min(3, len(recommended)))
    for i, product in enumerate(recommended):
        with cols[i % len(cols)]:
            product_card(product, f"local_ai_{i}", compact=True)

# ---------------- SESSION ----------------
defaults = {
    "logged_in": False,
    "user_email": "",
    "selected_product": None,
    "checkout_product": None,
    "checkout_qty": 1,
    "checkout_mode": None,
    "home_category": "All",
    "ai_chat": [],
    "open_message": False,
    "page": "🏠 Home",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- DATA HELPERS ----------------
def save_image(uploaded_file):
    if not uploaded_file:
        return ""
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(IMAGE_DIR, filename)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return path


def valid_upi_id(upi):
    return bool(re.fullmatch(r"[A-Za-z0-9._-]{2,}@[A-Za-z0-9._-]{2,}", upi.strip()))


def add_notification(email, title, body):
    if not email:
        return
    cur.execute(
        "INSERT INTO notifications(user_email,title,body) VALUES(?,?,?)",
        (email, title, body)
    )
    conn.commit()


def add_product(seller_name, seller_email, title, category, price, condition, description, contact, image, seller_upi):
    image_path = save_image(image)
    cur.execute("""
        INSERT INTO products
        (seller_name,seller_email,title,category,price,condition,description,contact,image,seller_upi,views,active)
        VALUES(?,?,?,?,?,?,?,?,?,?,0,1)
    """, (seller_name.strip(), seller_email, title.strip(), category, float(price), condition,
          description.strip(), contact.strip(), image_path, seller_upi.strip()))
    conn.commit()


def get_products(include_inactive=False):
    where = "" if include_inactive else "WHERE active=1"
    cur.execute(f"""
        SELECT id,seller_name,seller_email,title,category,price,condition,description,
               contact,image,seller_upi,created_at,views,active
        FROM products {where} ORDER BY id DESC
    """)
    return cur.fetchall()


def get_product(pid, include_inactive=False):
    where = "" if include_inactive else "AND active=1"
    cur.execute(f"""
        SELECT id,seller_name,seller_email,title,category,price,condition,description,
               contact,image,seller_upi,created_at,views,active
        FROM products WHERE id=? {where}
    """, (pid,))
    return cur.fetchone()


def increment_views(pid):
    cur.execute("UPDATE products SET views=COALESCE(views,0)+1 WHERE id=?", (pid,))
    conn.commit()


def add_to_cart(pid, quantity=1):
    cur.execute("SELECT id,quantity FROM cart WHERE user_email=? AND product_id=?",
                (st.session_state.user_email, pid))
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE cart SET quantity=? WHERE id=?", (row[1] + quantity, row[0]))
    else:
        cur.execute("INSERT INTO cart(user_email,product_id,quantity) VALUES(?,?,?)",
                    (st.session_state.user_email, pid, quantity))
    conn.commit()


def set_cart_quantity(pid, quantity):
    if quantity <= 0:
        remove_from_cart(pid)
    else:
        cur.execute("UPDATE cart SET quantity=? WHERE user_email=? AND product_id=?",
                    (quantity, st.session_state.user_email, pid))
        conn.commit()


def remove_from_cart(pid):
    cur.execute("DELETE FROM cart WHERE user_email=? AND product_id=?",
                (st.session_state.user_email, pid))
    conn.commit()


def get_cart():
    cur.execute("""
        SELECT c.product_id,c.quantity,p.title,p.price,p.image,p.seller_name,p.seller_email,p.seller_upi
        FROM cart c JOIN products p ON p.id=c.product_id
        WHERE c.user_email=? AND p.active=1 ORDER BY c.id DESC
    """, (st.session_state.user_email,))
    return cur.fetchall()


def is_favorite(pid):
    cur.execute("SELECT 1 FROM favorites WHERE user_email=? AND product_id=?",
                (st.session_state.user_email, pid))
    return cur.fetchone() is not None


def toggle_favorite(pid):
    if is_favorite(pid):
        cur.execute("DELETE FROM favorites WHERE user_email=? AND product_id=?",
                    (st.session_state.user_email, pid))
    else:
        cur.execute("INSERT OR IGNORE INTO favorites(user_email,product_id) VALUES(?,?)",
                    (st.session_state.user_email, pid))
    conn.commit()


def favorite_count(pid):
    cur.execute("SELECT COUNT(*) FROM favorites WHERE product_id=?", (pid,))
    return cur.fetchone()[0]


def get_favorites():
    cur.execute("""
        SELECT p.id,p.title,p.price,p.category,p.condition,p.image,p.seller_name,p.views
        FROM favorites f JOIN products p ON p.id=f.product_id
        WHERE f.user_email=? AND p.active=1 ORDER BY f.id DESC
    """, (st.session_state.user_email,))
    return cur.fetchall()


def get_my_listings():
    cur.execute("""
        SELECT id,title,category,price,condition,image,views,active,seller_upi
        FROM products WHERE seller_email=? ORDER BY id DESC
    """, (st.session_state.user_email,))
    return cur.fetchall()


def seller_rating(seller_email):
    cur.execute("SELECT AVG(rating),COUNT(*) FROM seller_reviews WHERE seller_email=?", (seller_email,))
    avg, count = cur.fetchone()
    return (round(avg, 1) if avg is not None else 0, count)


def get_orders():
    cur.execute("""
        SELECT id,product_id,product_title,seller_name,amount,quantity,payment_method,
               payment_status,order_status,created_at
        FROM orders WHERE user_email=? ORDER BY id DESC
    """, (st.session_state.user_email,))
    return cur.fetchall()


def get_seller_orders():
    cur.execute("""
        SELECT o.id,o.product_id,o.product_title,o.amount,o.quantity,o.buyer_name,
               o.buyer_phone,o.buyer_address,o.payment_method,o.payment_status,
               o.order_status,o.created_at,o.user_email
        FROM orders o JOIN products p ON p.id=o.product_id
        WHERE p.seller_email=? ORDER BY o.id DESC
    """, (st.session_state.user_email,))
    return cur.fetchall()


def update_order_status(order_id, status):
    cur.execute("SELECT user_email,product_title,seller_name FROM orders WHERE id=?", (order_id,))
    row = cur.fetchone()
    if not row:
        return
    cur.execute("UPDATE orders SET order_status=? WHERE id=?", (status, order_id))
    conn.commit()
    add_notification(row[0], f"Order #{order_id} updated", f"{row[1]} is now marked '{status}'.")


def place_order(pid, qty, buyer_name, phone, address, payment_method):
    product = get_product(pid)
    if not product:
        return None
    amount = float(product[5]) * qty
    title = product[3]
    seller = product[1]
    seller_email = product[2]
    cur.execute("""
        INSERT INTO orders
        (user_email,product_id,product_title,seller_name,amount,quantity,buyer_name,buyer_phone,buyer_address,
         payment_method,payment_status,order_status)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
    """, (st.session_state.user_email,pid,title,seller,amount,qty,buyer_name,phone,address,
          payment_method,"Pending","Placed"))
    order_id = cur.lastrowid
    conn.commit()
    add_notification(seller_email, "New order received", f"{title} — Order #{order_id} has been placed.")
    return order_id


def has_review(order_id):
    cur.execute("SELECT 1 FROM seller_reviews WHERE order_id=?", (order_id,))
    return cur.fetchone() is not None


def add_review(order_id, product_id, seller_email, rating, review):
    cur.execute("""
        INSERT OR IGNORE INTO seller_reviews(order_id,product_id,seller_email,buyer_email,rating,review)
        VALUES(?,?,?,?,?,?)
    """, (order_id,product_id,seller_email,st.session_state.user_email,int(rating),review.strip()))
    conn.commit()


def send_message(receiver_email, product_id, message):
    cur.execute("""
        INSERT INTO messages(sender_email,receiver_email,product_id,message)
        VALUES(?,?,?,?)
    """, (st.session_state.user_email,receiver_email,product_id,message.strip()))
    conn.commit()
    add_notification(receiver_email, "New message", f"You received a new marketplace message about product #{product_id}.")


def get_conversations():
    me = st.session_state.user_email
    cur.execute("""
        SELECT m.id,m.sender_email,m.receiver_email,m.product_id,m.message,m.is_read,m.created_at,
               p.title
        FROM messages m LEFT JOIN products p ON p.id=m.product_id
        WHERE m.sender_email=? OR m.receiver_email=?
        ORDER BY m.id DESC
    """, (me,me))
    return cur.fetchall()


def get_notifications():
    cur.execute("""
        SELECT id,title,body,is_read,created_at FROM notifications
        WHERE user_email=? ORDER BY id DESC LIMIT 50
    """, (st.session_state.user_email,))
    return cur.fetchall()


def unread_notifications():
    cur.execute("SELECT COUNT(*) FROM notifications WHERE user_email=? AND is_read=0",
                (st.session_state.user_email,))
    return cur.fetchone()[0]


def mark_notifications_read():
    cur.execute("UPDATE notifications SET is_read=1 WHERE user_email=?", (st.session_state.user_email,))
    conn.commit()


def upi_link_for(seller_upi, seller_name, product_title, amount):
    seller_upi = (seller_upi or "").strip()
    if not seller_upi:
        return ""
    return (
        "upi://pay"
        f"?pa={quote(seller_upi)}"
        f"&pn={quote(seller_name or 'JDCOEM Seller')}"
        f"&tn={quote('JDCOEM Marketplace - ' + product_title)}"
        f"&am={float(amount):.2f}&cu=INR"
    )


def generate_upi_qr(seller_upi, seller_name, product_title, amount):
    link = upi_link_for(seller_upi, seller_name, product_title, amount)
    if not link:
        return None, ""
    qr = qrcode.QRCode(version=1, box_size=8, border=4)
    qr.add_data(link)
    qr.make(fit=True)
    image = qr.make_image()
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue(), link


def product_card(product, key_prefix, compact=False):
    pid,seller,seller_email,title,category,price,condition,description,contact,image,seller_upi,created,views,active = product
    with st.container(border=True):
        if image and os.path.exists(image):
            st.image(image, use_container_width=True)
        else:
            st.markdown("<div style='height:160px;display:grid;place-items:center;border-radius:16px;background:rgba(79,70,229,.07);font-size:3rem'>📦</div>", unsafe_allow_html=True)
        st.markdown(f"### {title}")
        st.markdown(f"## {CURRENCY}{price:,.0f}")
        st.caption(f"{category} • {condition} • 👁️ {views}")
        rating,count = seller_rating(seller_email or "")
        st.caption(f"Seller: {seller} • ⭐ {rating if count else 'New'}")
        if not compact:
            st.write((description or "No description provided.")[:110] + ("…" if len(description or "") > 110 else ""))
        c1,c2 = st.columns(2)
        with c1:
            if st.button("👁️ View", key=f"{key_prefix}_view_{pid}", use_container_width=True):
                st.session_state.selected_product = pid
                increment_views(pid)
                st.rerun()
        with c2:
            fav = "💔" if is_favorite(pid) else "❤️"
            if st.button(fav, key=f"{key_prefix}_fav_{pid}", use_container_width=True):
                toggle_favorite(pid)
                st.rerun()
        if st.button("🛒 Add to Cart", key=f"{key_prefix}_cart_{pid}", use_container_width=True):
            add_to_cart(pid)
            st.toast("Added to cart 🛒")

        # Direct seller messaging from every product card
        if seller_email and seller_email != st.session_state.user_email:
            if st.button("💬 Message Seller", key=f"{key_prefix}_msg_{pid}", use_container_width=True):
                st.session_state.selected_product = pid
                st.session_state.open_message = True
                increment_views(pid)
                st.rerun()


def render_stats():
    products = get_products()
    cur.execute("SELECT COUNT(*) FROM user_accounts")
    users = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders")
    orders = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(amount),0) FROM orders WHERE order_status!='Cancelled'")
    sales = cur.fetchone()[0]
    cols = st.columns(4)
    values = [("🛍️",len(products),"Active Products"),("👥",users,"Members"),("📦",orders,"Orders"),("💰",f"{CURRENCY}{sales:,.0f}","Order Value")]
    for col,(icon,value,label) in zip(cols,values):
        with col:
            st.markdown(f"<div class='stat-card'><div>{icon}</div><div class='stat-number'>{value}</div><div>{label}</div></div>", unsafe_allow_html=True)

# ---------------- LOGIN ----------------
if not st.session_state.logged_in:
    st.markdown("<div style='height:4vh'></div>", unsafe_allow_html=True)
    st.markdown("<div class='hero'><span class='tag'>🎓 JDCOEM Campus Marketplace</span><h1>Buy • Sell • Discover</h1><p>One place for students to discover useful college products and sell their own items.</p></div>", unsafe_allow_html=True)
    left, center, right = st.columns([1,1.35,1])
    with center:
        login_tab, register_tab = st.tabs(["🔐 Login", "📝 Create Account"])
        with login_tab:
            email = st.text_input("Email Address", placeholder="you@example.com", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            if st.button("🚀 Login", type="primary", use_container_width=True):
                clean = email.strip().lower()
                if not valid_email(clean):
                    st.error("Please enter a valid email address.")
                elif authenticate(clean,password):
                    st.session_state.logged_in = True
                    st.session_state.user_email = clean
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
        with register_tab:
            st.caption("Any valid email can be used. No OTP is required in this version.")
            email = st.text_input("Email Address", placeholder="you@example.com", key="register_email")
            password = st.text_input("Create Password", type="password", key="register_password")
            confirm = st.text_input("Confirm Password", type="password", key="register_confirm")
            if st.button("✅ Create Account", type="primary", use_container_width=True):
                clean = email.strip().lower()
                if not valid_email(clean): st.error("Please enter a valid email address.")
                elif len(password) < MIN_PASSWORD_LENGTH: st.error(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
                elif password != confirm: st.error("Passwords do not match.")
                elif user_exists(clean): st.error("This email is already registered. Please login.")
                else:
                    register_user(clean,password)
                    st.success("🎉 Account created. You can now login.")
    st.stop()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🎓 JDCOEM")
    st.caption(st.session_state.user_email)
    badge = "🛡️ Admin" if is_admin(st.session_state.user_email) else "🎓 Student"
    st.caption(badge)
    st.divider()

    notif = unread_notifications()
    menu_items = [
        "🏠 Home","🔎 Marketplace","➕ Sell Product","🛒 My Cart",
        "📦 My Orders","❤️ Favorites","👤 My Listings","💬 Messages","🤖 AI Assistant",
        f"🔔 Notifications ({notif})" if notif else "🔔 Notifications",
        "📊 Seller Dashboard","⚙️ My Profile"
    ]
    if is_admin(st.session_state.user_email):
        menu_items.append("🛡️ Admin Dashboard")

    menu = st.radio("MENU", menu_items, key="sidebar_menu")
    st.divider()
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_email = ""
        st.session_state.selected_product = None
        st.session_state.checkout_product = None
        st.rerun()

# ---------------- TOP BAR ----------------
head1, head2 = st.columns([5,1])
with head1:
    st.title("🎓 JDCOEM Marketplace")
    st.caption("Buy • Sell • Connect — a modern student marketplace")
with head2:
    cart_count = sum(x[1] for x in get_cart())
    st.metric("🛒 Cart", cart_count)

# =========================================================
# PRODUCT DETAIL
# =========================================================
if st.session_state.selected_product is not None:
    product = get_product(st.session_state.selected_product)
    if not product:
        st.warning("This product is no longer available.")
        st.session_state.selected_product = None
        st.rerun()
    pid,seller,seller_email,title,category,price,condition,description,contact,image,seller_upi,created,views,active = product
    st.button("← Back", on_click=lambda: st.session_state.update(selected_product=None))
    st.divider()
    left,right = st.columns([1.05,1.2])
    with left:
        if image and os.path.exists(image): st.image(image,use_container_width=True)
        else: st.info("No product image")
    with right:
        st.markdown(f"<span class='badge'>{category}</span> <span class='badge'>{condition}</span>",unsafe_allow_html=True)
        st.header(title)
        st.markdown(f"# {CURRENCY}{price:,.0f}")
        rating,count = seller_rating(seller_email or "")
        st.write(f"⭐ {rating if count else 'New'} ({count} review{'s' if count!=1 else ''}) • 👁️ {views} views • ❤️ {favorite_count(pid)} favorites")
        st.write(f"**Seller:** {seller}")
        st.write(f"**Description:** {description or 'No description provided.'}")
        st.write(f"**Seller contact:** {contact}")
        st.write(f"**Listed:** {created}")
        if seller_upi: st.info(f"💳 Seller UPI: {seller_upi}")
        c1,c2,c3 = st.columns(3)
        with c1:
            if st.button("🛒 Add to Cart",use_container_width=True): add_to_cart(pid); st.toast("Added to cart 🛒")
        with c2:
            if st.button("❤️ Favorite",use_container_width=True): toggle_favorite(pid); st.rerun()
        with c3:
            if st.button("⚡ Buy Product",type="primary",use_container_width=True):
                # Open checkout immediately; the seller-specific UPI QR is shown at the top.
                st.session_state.checkout_product=pid
                st.session_state.checkout_qty=1
                st.session_state.checkout_mode=None
                # Exit product details so the checkout block can render immediately.
                st.session_state.selected_product=None
                st.rerun()

        if seller_email and seller_email != st.session_state.user_email:
            with st.expander("💬 Message Seller", expanded=st.session_state.get("open_message", False)):
                msg = st.text_area("Your message", placeholder="Is this product still available?", key=f"msg_{pid}")
                if st.button("📨 Send Message", key=f"sendmsg_{pid}", type="primary", use_container_width=True):
                    if msg.strip():
                        send_message(seller_email, pid, msg)
                        st.success("✅ Message sent to the seller!")
                        st.session_state.open_message = False
                    else:
                        st.error("Write a message first.")
            # Only auto-open once; normal product visits keep the expander closed.
            st.session_state.open_message = False

        if seller_email and seller_email != st.session_state.user_email:
            with st.expander("🚩 Report Listing"):
                reason = st.selectbox("Reason",["Wrong information","Spam","Inappropriate listing","Other"],key=f"reason_{pid}")
                if st.button("Submit Report",key=f"report_{pid}"):
                    cur.execute("INSERT INTO reports(product_id,reporter_email,reason) VALUES(?,?,?)",
                                (pid,st.session_state.user_email,reason));conn.commit();st.success("Report submitted for review.")
    st.stop()

# =========================================================
# CHECKOUT
# =========================================================
if st.session_state.checkout_product is not None:
    product = get_product(st.session_state.checkout_product)
    if product:
        pid,seller,seller_email,title,category,price,condition,description,contact,image,seller_upi,created,views,active = product
        qty = max(1,int(st.session_state.checkout_qty))
        total = float(price)*qty
        st.header("🛒 Checkout")
        st.write(f"### {title}")
        st.write(f"Seller: **{seller}** • Quantity: **{qty}** • Total: **{CURRENCY}{total:,.2f}**")
        if seller_upi:
            qr_bytes,link = generate_upi_qr(seller_upi,seller,title,total)
            a,b=st.columns([1,1.6])
            with a:
                st.image(qr_bytes, caption=f"Seller QR — {CURRENCY}{total:,.2f}", width=250)
            with b:
                st.subheader("💳 Seller UPI Payment")
                st.success("Your seller's payment QR is ready. Scan it with GPay, PhonePe or Paytm.")
                st.write(f"Seller UPI: `{seller_upi}`")
                st.code(link,language="text")
                st.caption("Before paying, verify the recipient name and amount in your UPI app.")
        else:
            st.warning("Seller has not added a UPI ID. You can choose Pay on meeting.")

        if st.button("← Cancel Checkout"):
            st.session_state.checkout_product=None;st.rerun()

        with st.form("checkout_form"):
            buyer_name=st.text_input("👤 Full Name")
            phone=st.text_input("📱 Phone Number")
            address=st.text_area("📍 Pickup / Meeting Address")
            payment_options = (
                ["UPI (GPay / PhonePe / Paytm)", "Cash on Delivery (COD)", "Pay on meeting"]
                if seller_upi
                else ["Cash on Delivery (COD)", "Pay on meeting"]
            )
            payment_method = st.radio(
                "💳 Payment Method",
                payment_options,
                help="Choose UPI to pay using the seller QR code, or select COD to pay when you receive the product."
            )
            submit=st.form_submit_button("🛍️ Place Order",type="primary",use_container_width=True)
            if submit:
                if not buyer_name.strip() or not phone.strip() or not address.strip():
                    st.error("Please fill all buyer details.")
                else:
                    oid=place_order(pid,qty,buyer_name,phone,address,payment_method)
                    if st.session_state.checkout_mode=="cart": remove_from_cart(pid)
                    st.session_state.checkout_product=None
                    st.session_state.checkout_mode=None
                    st.success(f"✅ Order #{oid} placed successfully!")
                    st.balloons()
                    st.rerun()
    else:
        st.session_state.checkout_product=None
    st.stop()

# =========================================================
# HOME
# =========================================================
if menu == "🏠 Home":
    st.markdown("<div class='hero'><span class='tag'>🎓 Built for student life</span><h1>Buy. Sell. Connect.</h1><p>Find books, calculators, electronics, accessories and other useful campus products — all in one place.</p></div>",unsafe_allow_html=True)
    render_stats()
    st.write("")
    st.subheader("🧭 Explore Categories")
    icons={"Notes & Books":"📚","Electronics":"💻","Calculators":"🧮","Accessories":"🎒","College Essentials":"🏫","Hostel Items":"🛏️","Other":"📦"}

    # Category cards are real Streamlit buttons, so clicking one filters listings.
    all_col, *category_cols = st.columns([1.0, 1, 1, 1, 1, 1, 1, 1])
    with all_col:
        if st.button("🛍️ All Products", key="home_cat_all", use_container_width=True,
                     type="primary" if st.session_state.home_category == "All" else "secondary"):
            st.session_state.home_category = "All"
            st.rerun()

    for col, cat in zip(category_cols, CATEGORIES):
        with col:
            if st.button(f"{icons[cat]}\\n{cat}", key=f"home_cat_{cat}", use_container_width=True,
                         type="primary" if st.session_state.home_category == cat else "secondary"):
                st.session_state.home_category = cat
                st.rerun()

    st.write("")
    products = get_products()
    selected_category = st.session_state.home_category
    if selected_category == "All":
        visible_products = products
        st.subheader("🔥 Latest Listings")
    else:
        visible_products = [p for p in products if p[4] == selected_category]
        st.subheader(f"{icons[selected_category]} {selected_category} Products")

    if not visible_products:
        if selected_category == "All":
            st.info("No products yet. Be the first seller!")
        else:
            st.info(f"No products are listed in {selected_category} yet.")
    else:
        cols = st.columns(4)
        for i, p in enumerate(visible_products[:8] if selected_category == "All" else visible_products):
            with cols[i % 4]:
                product_card(p, f"home_{selected_category}_{i}", compact=True)
    st.subheader("✨ Why use JDCOEM Marketplace?")
    a,b,c=st.columns(3)
    with a: st.markdown("### 🔎 Easy Discovery\nSearch and filter products by category, condition and price.")
    with b: st.markdown("### 💳 Seller UPI\nSellers can attach their own UPI ID and generate a product-specific QR.")
    with c: st.markdown("### 💬 Campus Connect\nMessage sellers, manage orders and leave reviews after purchases.")

# =========================================================
# MARKETPLACE
# =========================================================
elif menu == "🔎 Marketplace":
    st.header("🔎 Marketplace")
    search=st.text_input("Search",placeholder="Try: calculator, C programming, laptop...")
    f1,f2,f3,f4=st.columns(4)
    with f1: category=st.selectbox("Category",["All"]+CATEGORIES)
    with f2: condition=st.selectbox("Condition",["All"]+CONDITIONS)
    with f3: min_price=st.number_input("Min Price",min_value=0.0,value=0.0,step=100.0)
    with f4: max_price=st.number_input("Max Price",min_value=0.0,value=0.0,step=100.0,help="0 means no maximum")
    sort=st.selectbox("Sort by",["Newest","Price: Low to High","Price: High to Low","Most Viewed"])
    products=get_products()
    filtered=[]
    for p in products:
        _,_,_,title,cat,price,cond,desc,*_=p
        hay=f"{title} {cat} {desc or ''}".lower()
        if search and search.lower() not in hay: continue
        if category!="All" and cat!=category: continue
        if condition!="All" and cond!=condition: continue
        if price < min_price: continue
        if max_price>0 and price>max_price: continue
        filtered.append(p)
    if sort=="Price: Low to High": filtered.sort(key=lambda x:x[5])
    elif sort=="Price: High to Low": filtered.sort(key=lambda x:x[5],reverse=True)
    elif sort=="Most Viewed": filtered.sort(key=lambda x:x[12],reverse=True)
    st.caption(f"{len(filtered)} product(s) found")
    if not filtered: st.info("No products match your filters.")
    else:
        cols=st.columns(3)
        for i,p in enumerate(filtered):
            with cols[i%3]: product_card(p,"market")

# =========================================================
# SELL
# =========================================================
elif menu == "➕ Sell Product":
    st.header("➕ Sell a Product")
    st.info("You can publish unlimited listings. Add a UPI ID to enable a payment QR on checkout.")
    profile=getattr(st.session_state,"user_email","")
    with st.form("new_product_form",clear_on_submit=True):
        c1,c2=st.columns(2)
        with c1:
            seller_name=st.text_input("👤 Seller Name",value=profile.split("@")[0].title())
            title=st.text_input("📦 Product Name")
            category=st.selectbox("📂 Category",CATEGORIES)
            price=st.number_input("💰 Price (₹)",min_value=1.0,step=50.0)
        with c2:
            condition=st.selectbox("⭐ Condition",CONDITIONS)
            contact=st.text_input("📞 Contact Number")
            seller_upi=st.text_input("💳 Your UPI ID",placeholder="name@upi")
            image=st.file_uploader("📸 Product Photo",type=["jpg","jpeg","png","webp"])
        description=st.text_area("📝 Description",placeholder="Mention condition, specifications, reason for selling, pickup details...")
        submit=st.form_submit_button("🚀 Publish Product",type="primary",use_container_width=True)
        if submit:
            if not all([seller_name.strip(),title.strip(),contact.strip(),description.strip(),image]): st.error("Please fill all required fields and upload a photo.")
            elif not valid_upi_id(seller_upi): st.error("Enter a valid UPI ID such as name@upi.")
            else:
                add_product(seller_name,st.session_state.user_email,title,category,price,condition,description,contact,image,seller_upi)
                st.success("🎉 Product published successfully!")
                st.balloons()

# =========================================================
# CART
# =========================================================
elif menu == "🛒 My Cart":
    st.header("🛒 My Cart")
    items=get_cart()
    if not items: st.info("Your cart is empty. Explore the marketplace to add products.")
    else:
        total=0
        for pid,qty,title,price,image,seller,seller_email,seller_upi in items:
            with st.container(border=True):
                a,b,c=st.columns([1,2.2,1])
                with a:
                    if image and os.path.exists(image): st.image(image,use_container_width=True)
                with b:
                    st.subheader(title);st.write(f"{CURRENCY}{price:,.0f} each");st.caption(f"Seller: {seller}")
                with c:
                    new_qty=st.number_input("Qty",min_value=1,max_value=10,value=qty,key=f"qty_{pid}")
                    if new_qty!=qty: set_cart_quantity(pid,new_qty);st.rerun()
                    if st.button("⚡ Buy",key=f"cart_buy_{pid}",type="primary",use_container_width=True):
                        st.session_state.checkout_product=pid;st.session_state.checkout_qty=qty;st.session_state.checkout_mode="cart";st.rerun()
                    if st.button("❌ Remove",key=f"cart_remove_{pid}",use_container_width=True): remove_from_cart(pid);st.rerun()
                total += float(price)*qty
        st.divider();st.markdown(f"# Cart Total: {CURRENCY}{total:,.2f}")

# =========================================================
# ORDERS + REVIEWS
# =========================================================
elif menu == "📦 My Orders":
    st.header("📦 My Orders")
    orders=get_orders()
    if not orders: st.info("You have no orders yet.")
    for o in orders:
        oid,pid,title,seller,amount,qty,method,pay_status,status,created=o
        with st.container(border=True):
            a,b=st.columns([3,1])
            with a:
                st.markdown(f"### Order #{oid} — {title}")
                st.write(f"{CURRENCY}{amount:,.2f} • Qty {qty} • Seller: {seller}")
                st.caption(f"{created} • Payment: {method} • Payment status: {pay_status}")
            with b:
                st.metric("Status",status)
            if status=="Completed" and not has_review(oid):
                with st.expander("⭐ Rate this seller"):
                    rating=st.slider("Rating",1,5,5,key=f"rating_{oid}")
                    review=st.text_area("Review",key=f"review_{oid}",placeholder="How was your buying experience?")
                    if st.button("Submit Review",key=f"review_btn_{oid}",type="primary"):
                        cur.execute("SELECT seller_email FROM products WHERE id=?",(pid,));row=cur.fetchone()
                        if row:
                            add_review(oid,pid,row[0],rating,review);add_notification(row[0],"New seller review",f"You received a {rating}/5 review for {title}.");st.success("Review submitted!");st.rerun()
            elif status=="Completed": st.caption("⭐ Review submitted")

# =========================================================
# FAVORITES
# =========================================================
elif menu == "❤️ Favorites":
    st.header("❤️ Favorites")
    favs=get_favorites()
    if not favs: st.info("No favorites yet.")
    else:
        cols=st.columns(3)
        for i,(pid,title,price,category,condition,image,seller,views) in enumerate(favs):
            with cols[i%3]:
                with st.container(border=True):
                    if image and os.path.exists(image): st.image(image,use_container_width=True)
                    st.subheader(title);st.markdown(f"## {CURRENCY}{price:,.0f}");st.caption(f"{category} • {condition} • {seller}")
                    if st.button("View",key=f"fv_{pid}",use_container_width=True): st.session_state.selected_product=pid;increment_views(pid);st.rerun()
                    if st.button("💔 Remove",key=f"fr_{pid}",use_container_width=True): toggle_favorite(pid);st.rerun()

# =========================================================
# MY LISTINGS
# =========================================================
elif menu == "👤 My Listings":
    st.header("👤 My Listings")
    listings=get_my_listings()
    if not listings: st.info("You haven't listed any products yet.")
    else:
        st.success(f"You have {len(listings)} listing(s).")
        for pid,title,category,price,condition,image,views,active,seller_upi in listings:
            with st.container(border=True):
                a,b,c=st.columns([1,2,1])
                with a:
                    if image and os.path.exists(image): st.image(image,use_container_width=True)
                with b:
                    st.subheader(title);st.write(f"{CURRENCY}{price:,.0f}");st.caption(f"{category} • {condition} • 👁️ {views} views");st.caption("🟢 Active" if active else "🔴 Hidden")
                with c:
                    if st.button("View",key=f"mlv_{pid}"): st.session_state.selected_product=pid;st.rerun()
                    label="Hide" if active else "Publish"
                    if st.button(f"{('🙈' if active else '👁️')} {label}",key=f"mlt_{pid}"):
                        cur.execute("UPDATE products SET active=? WHERE id=?",(0 if active else 1,pid));conn.commit();st.rerun()

# =========================================================
# MESSAGES
# =========================================================
elif menu == "🤖 AI Assistant":
    st.header("🤖 AI Shopping Assistant")
    st.caption("API-free smart assistant • English • Hindi • Hinglish • Marathi • mixed language")

    st.success("🔒 Privacy-friendly mode: recommendations run locally from your marketplace database. No API key or OpenAI account is required.")

    if st.session_state.get("ai_chat"):
        if st.button("🗑️ Clear Chat", key="clear_ai_chat"):
            st.session_state.ai_chat = []
            st.rerun()

    for item in st.session_state.ai_chat:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])

    st.markdown("#### 💡 Try asking")
    examples = [
        "₹1000 ke andar CSE ke liye kya useful hai?",
        "मला 1500 रुपयांच्या आत study साठी काही पाहिजे",
        "Show used electronics under ₹2000",
        "Mujhe coding ke liye books ya accessories suggest karo",
    ]
    ex_cols = st.columns(2)
    for i, example in enumerate(examples):
        with ex_cols[i % 2]:
            if st.button(example, key=f"ai_example_{i}", use_container_width=True):
                st.session_state.ai_pending_prompt = example

    pending = st.session_state.pop("ai_pending_prompt", None)
    user_prompt = pending or st.chat_input("Example: ₹1500 ke andar CSE ke liye kya useful hai?")
    if user_prompt:
        history = list(st.session_state.ai_chat)
        st.session_state.ai_chat.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
        with st.chat_message("assistant"):
            with st.spinner("🔎 Marketplace products check kar raha hoon..."):
                answer, product_ids = local_assistant_reply(user_prompt)
            st.markdown(answer)
        st.session_state.ai_chat.append({"role": "assistant", "content": answer})
        render_ai_recommendations(product_ids)

elif menu == "💬 Messages":
    st.header("💬 Messages")
    msgs=get_conversations()
    if not msgs: st.info("No messages yet. Open a product and message its seller.")
    else:
        for mid,sender,receiver,pid,msg,is_read,created,title in msgs:
            incoming=receiver==st.session_state.user_email
            with st.container(border=True):
                st.caption(("📩 From " if incoming else "📤 To ")+ (sender if incoming else receiver) + f" • {created}")
                if title: st.markdown(f"**Product:** {title}")
                st.write(msg)
                if incoming and not is_read:
                    cur.execute("UPDATE messages SET is_read=1 WHERE id=?",(mid,));conn.commit()

# =========================================================
# NOTIFICATIONS
# =========================================================
elif menu.startswith("🔔 Notifications"):
    st.header("🔔 Notifications")
    if st.button("✓ Mark all as read"): mark_notifications_read();st.rerun()
    notes=get_notifications()
    if not notes: st.info("You're all caught up.")
    for nid,title,body,is_read,created in notes:
        with st.container(border=True):
            st.markdown(f"### {'🔵 ' if not is_read else ''}{title}")
            st.write(body);st.caption(created)

# =========================================================
# SELLER DASHBOARD
# =========================================================
elif menu == "📊 Seller Dashboard":
    st.header("📊 Seller Dashboard")
    listings=get_my_listings()
    seller_orders=get_seller_orders()
    total_views=sum(x[6] for x in listings)
    cur.execute("SELECT COALESCE(SUM(amount),0) FROM orders o JOIN products p ON p.id=o.product_id WHERE p.seller_email=? AND o.order_status!='Cancelled'",(st.session_state.user_email,))
    revenue=cur.fetchone()[0]
    avg_rating,count=seller_rating(st.session_state.user_email)
    cols=st.columns(4)
    for col,label,value in zip(cols,["Listings","Views","Orders","Rating"],[len(listings),total_views,len(seller_orders),f"{avg_rating}/5" if count else "New"]):
        with col: st.metric(label,value)
    st.subheader("📦 Incoming Orders")
    if not seller_orders: st.info("No orders for your listings yet.")
    for o in seller_orders:
        oid,pid,title,amount,qty,buyer_name,buyer_phone,buyer_address,method,pay_status,status,created,buyer_email=o
        with st.container(border=True):
            st.markdown(f"### Order #{oid} — {title}")
            st.write(f"{CURRENCY}{amount:,.2f} • Qty {qty} • Buyer: {buyer_name}")
            st.caption(f"Phone: {buyer_phone} • Pickup: {buyer_address} • {created}")
            c1,c2=st.columns([2,1])
            with c1: st.write(f"Payment: **{method}** • Status: **{pay_status}**")
            with c2:
                new_status=st.selectbox("Order status",ORDER_STATUSES,index=ORDER_STATUSES.index(status) if status in ORDER_STATUSES else 0,key=f"os_{oid}")
                if st.button("Update",key=f"ou_{oid}"):
                    update_order_status(oid,new_status);st.success("Updated");st.rerun()
    st.subheader("📈 Your Top Listings")
    top=sorted(listings,key=lambda x:x[6],reverse=True)[:5]
    for x in top: st.write(f"**{x[1]}** — 👁️ {x[6]} views — {CURRENCY}{x[3]:,.0f}")

# =========================================================
# PROFILE
# =========================================================
elif menu == "⚙️ My Profile":
    st.header("⚙️ My Profile")
    cur.execute("SELECT email,display_name,phone,college,created_at FROM user_accounts WHERE email=?",(st.session_state.user_email,))
    row=cur.fetchone()
    if row:
        email,display_name,phone,college,created_at=row
        with st.form("profile_form"):
            name=st.text_input("Display Name",value=display_name or "")
            phone_new=st.text_input("Phone",value=phone or "")
            college_new=st.text_input("College / Department",value=college or "")
            if st.form_submit_button("💾 Save Profile",type="primary"):
                cur.execute("UPDATE user_accounts SET display_name=?,phone=?,college=? WHERE email=?",(name.strip(),phone_new.strip(),college_new.strip(),email));conn.commit();st.success("Profile updated!")
        st.caption(f"Account created: {created_at}")
    st.divider()
    st.subheader("🔐 Account Security")
    with st.form("password_form"):
        old=st.text_input("Current Password",type="password")
        new=st.text_input("New Password",type="password")
        confirm=st.text_input("Confirm New Password",type="password")
        if st.form_submit_button("Change Password"):
            if not authenticate(email,old): st.error("Current password is incorrect.")
            elif len(new)<MIN_PASSWORD_LENGTH: st.error(f"New password must be at least {MIN_PASSWORD_LENGTH} characters.")
            elif new!=confirm: st.error("New passwords do not match.")
            else:
                cur.execute("UPDATE user_accounts SET password_hash=? WHERE email=?",(hash_password(new),email));conn.commit();st.success("Password changed successfully.")

# =========================================================
# ADMIN
# =========================================================
elif menu == "🛡️ Admin Dashboard":
    if not is_admin(st.session_state.user_email):
        st.error("Admin access required.");st.stop()
    st.header("🛡️ Admin Dashboard")
    all_products=get_products(include_inactive=True)
    cur.execute("SELECT COUNT(*) FROM user_accounts");users=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders");orders=cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(amount),0) FROM orders WHERE order_status!='Cancelled'");sales=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM reports WHERE status='Open'");open_reports=cur.fetchone()[0]
    cols=st.columns(4)
    for col,label,value in zip(cols,["Users","Products","Orders","Open Reports"],[users,len(all_products),orders,open_reports]):
        with col: st.metric(label,value)
    st.metric("Total Order Value",f"{CURRENCY}{sales:,.0f}")

    tab1,tab2=st.tabs(["🛍️ Products","🚩 Reports"])
    with tab1:
        for p in all_products:
            pid,seller,seller_email,title,category,price,condition,description,contact,image,upi,created,views,active=p
            with st.container(border=True):
                a,b,c=st.columns([1,3,1])
                with a:
                    if image and os.path.exists(image): st.image(image,use_container_width=True)
                with b:
                    st.markdown(f"### {title}");st.write(f"{CURRENCY}{price:,.0f} • {category} • Seller: {seller}");st.caption(f"Status: {'Active' if active else 'Hidden'} • Views: {views}")
                with c:
                    if st.button("🗑️ Hide" if active else "👁️ Publish",key=f"admin_toggle_{pid}"):
                        cur.execute("UPDATE products SET active=? WHERE id=?",(0 if active else 1,pid));conn.commit();st.rerun()
                    if st.button("Delete",key=f"admin_delete_{pid}"):
                        cur.execute("DELETE FROM products WHERE id=?",(pid,));cur.execute("DELETE FROM favorites WHERE product_id=?",(pid,));cur.execute("DELETE FROM cart WHERE product_id=?",(pid,));conn.commit();st.rerun()
    with tab2:
        cur.execute("""
            SELECT r.id,r.product_id,r.reporter_email,r.reason,r.status,r.created_at,p.title
            FROM reports r LEFT JOIN products p ON p.id=r.product_id ORDER BY r.id DESC
        """)
        reports=cur.fetchall()
        if not reports: st.info("No reports.")
        for rid,pid,reporter,reason,status,created,title in reports:
            with st.container(border=True):
                st.write(f"### Report #{rid} — {title or 'Deleted product'}")
                st.write(f"Reason: **{reason}** • Reporter: {reporter} • Status: {status}")
                if status=="Open":
                    if st.button("✓ Mark Resolved",key=f"resolve_{rid}"):
                        cur.execute("UPDATE reports SET status='Resolved' WHERE id=?",(rid,));conn.commit();st.rerun()

st.divider()
st.caption("JDCOEM Marketplace • Advanced college marketplace demo • Payment contact: " + PAYMENT_NUMBER)
