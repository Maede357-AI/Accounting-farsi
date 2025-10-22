import requests
import time
from supabase import create_client

# ==== تنظیمات ====
TOKEN = "8075642830:AAFmWz7G5bfGaFb_KHRk0xPWlW30qR7eh2Y"
API_URL = f"https://api.telegram.org/bot{TOKEN}"  # ← فاصله حذف شد

# === Supabase ===
SUPABASE_URL = "https://gtcmpytagpqgqfgaszyn.supabase.co"  # ← فاصله حذف شد
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imd0Y21weXRhZ3BxZ3FmZ2FzenluIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjEwMDIzNDYsImV4cCI6MjA3NjU3ODM0Nn0.ZZqIpjgwDniK5VITA46ksWzZGdleHbu8_8S-IPRzXnM"

# ⚠️ این خط ضروری است:
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# لیست اصلی منو
MENU_OPTIONS = [
    "قطعات یدکی",
    "لایت باکس",
    "لمینت",
    "مدیا",
    "جوهر"
]

# زیرمنوها
SUB_MENU = {
    "قطعات یدکی": [
        "رولر", "تسمه", "پولی", "شفت و محور", "موتور استپر",
        "فریم یا بدنه نگهدارنده", "نازل کلینر", "پمپ جوهر", "پایه تنظیم ارتفاع"
    ],
    "لایت باکس": [
        "فریم لس", "تابلو مغازه", "نمایشگاهی", "دایره", "ایستاده",
        "دوطرفه", "کریستالی", "مگنتی", "اسنپ فریم", "شهری"
    ],
    "لمینت": ["براق", "مات", "سرد", "گرم", "بافت دار", "ضد خش"],
    "مدیا": ["پارچه", "پر", "کاغذ", "استیکر", "کاغذ دیواری"],
    "جوهر": ["UV", "Eco"]
}

# ==== متغیرهای وضعیت ====
last_update_id = None
user_states = {}      # {chat_id: state}
user_selections = {}  # {chat_id: [{"main": "", "sub": ""}, ...]}

# ==== توابع کمکی ====
def send_message(chat_id, text):
    try:
        requests.post(f"{API_URL}/sendMessage", data={"chat_id": chat_id, "text": text}, timeout=10)
    except Exception as e:
        print("خطا در ارسال پیام:", e)

# ==== توابع پردازش ====
def handle_start(chat_id, user_name):
    send_message(chat_id, "هر چی برای ساخت نیاز داری، از ما بگیر!\nخانه طراحان سام، همراه مطمئن شما در دنیای چاپ و تبلیغات.")
    send_message(chat_id, "لطفاً کلمهٔ 'بعدی' را وارد کنید تا قسمت بعدی نمایش داده بشه.")
    return "awaiting_next"

def handle_next(chat_id, user_name):
    send_message(chat_id, "سلام من مائده هستم و این ربات به صورت آزمایشی طراحی شده.")
    send_message(chat_id, "لطفاً یکی از موارد زیر را انتخاب کنید:\n\n" + "\n".join(MENU_OPTIONS))
    return "awaiting_choice"

def handle_choice(chat_id, text):
    if text in MENU_OPTIONS:
        send_message(chat_id, f"شما {text} را انتخاب کردید.\nلطفاً یکی از موارد زیر را انتخاب کنید:\n\n" + "\n".join(SUB_MENU[text]))
        user_selections.setdefault(chat_id, []).append({"main": text, "sub": ""})
        return f"awaiting_subchoice|{text}"
    else:
        send_message(chat_id, "لطفاً فقط یکی از موارد زیر را وارد کنید:\n" + "\n".join(MENU_OPTIONS))
        return "awaiting_choice"

def handle_subchoice(chat_id, text, main_choice):
    if text in SUB_MENU[main_choice]:
        user_selections[chat_id][-1]["sub"] = text
        send_message(chat_id, f"شما {text} را انتخاب کردید.\nبرای ثبت تایپ کنید: ثبت\nبرای لغو تایپ کنید: لغو")
        return f"awaiting_confirm|{main_choice}|{text}"
    else:
        send_message(chat_id, "لطفاً یکی از موارد زیر را انتخاب کنید:\n" + "\n".join(SUB_MENU[main_choice]))
        return f"awaiting_subchoice|{main_choice}"

def handle_confirm(chat_id, text, main_choice, sub_choice):
    if text == "ثبت":
        send_message(chat_id, "آیا چیز جدیدی می‌خواین ثبت کنید؟\nبرای ثبت بله تایپ کنید\nواگرنه خیر")
        return f"awaiting_new_request|{main_choice}|{sub_choice}"
    elif text == "لغو":
        if chat_id in user_selections and user_selections[chat_id]:
            user_selections[chat_id].pop()
        send_message(chat_id, "آیا چیز جدیدی می‌خواین ثبت کنید؟\nبرای ثبت بله تایپ کنید\nواگرنه خیر")
        return f"awaiting_new_request|none|none"
    else:
        send_message(chat_id, "لطفاً فقط 'ثبت' یا 'لغو' را وارد کنید.")
        return f"awaiting_confirm|{main_choice}|{sub_choice}"

def handle_new_request(chat_id, text, main_choice, sub_choice):
    if text == "بله":
        send_message(chat_id, "لطفاً یکی از موارد زیر را انتخاب کنید:\n\n" + "\n".join(MENU_OPTIONS))
        return "awaiting_choice"
    elif text == "خیر":
        send_message(chat_id, "اسمتون و شماره تماس را وارد کنید (مثلاً: علی 09123456789).")
        return f"awaiting_contact|none|none"
    else:
        send_message(chat_id, "لطفاً فقط 'بله' یا 'خیر' را وارد کنید.")
        return f"awaiting_new_request|{main_choice}|{sub_choice}"

def handle_contact(chat_id, text, main_choice, sub_choice):
    parts = text.split()
    name = " ".join(parts[:-1]) if len(parts) > 1 else "ناشناس"
    phone = parts[-1] if len(parts) > 0 else "ناشناس"

    # جمع‌آوری تمام main و sub در یک رشته
    main_list = [sel["main"] for sel in user_selections.get(chat_id, [])]
    sub_list = [sel["sub"] for sel in user_selections.get(chat_id, [])]

    # تبدیل به رشته با جداکننده (مثلاً کاما)
    main_str = ", ".join(main_list)
    sub_str = ", ".join(sub_list)

    # ذخیره در یک ردیف
    try:
        supabase.table("orders").insert({
            "name": name,
            "phone": phone,
            "main": main_str,
            "sub": sub_str
        }).execute()

        selections_text = "\n".join([f"{s['main']} - {s['sub']}" for s in user_selections.get(chat_id, [])])
        send_message(chat_id, f"✅ ثبت شد.\n\nانتخاب شما:\n{selections_text}\nاطلاعات تماس: {text}\nهمکاران ما به‌زودی با شما تماس می‌گیرند 🙏")

    except Exception as e:
        print("خطا در ذخیره در Supabase:", e)
        send_message(chat_id, "❌ خطایی در ثبت اطلاعات رخ داد. لطفاً دوباره امتحان کنید.")

    # پاک کردن انتخاب‌ها
    user_selections[chat_id] = []
    return "finished"

# ==== دریافت آپدیت‌ها از تلگرام ====
def get_updates():
    global last_update_id
    params = {"timeout": 10}
    if last_update_id:
        params["offset"] = last_update_id + 1
    try:
        r = requests.get(f"{API_URL}/getUpdates", params=params, timeout=20)
        return r.json()
    except Exception as e:
        print("خطا در دریافت آپدیت:", e)
        return None

# ==== حلقه اصلی ====
def main_loop():
    global last_update_id
    print("🤖 ربات شروع به کار کرد ...")

    while True:
        updates = get_updates()
        if not updates or not updates.get("ok"):
            time.sleep(1)
            continue

        for u in updates.get("result", []):
            uid = u["update_id"]
            message = u.get("message", {})
            if not message:
                continue

            chat_id = message["chat"]["id"]
            text = message.get("text", "").strip()
            user_name = message["from"].get("first_name", "")

            if text == "/start":
                user_states[chat_id] = handle_start(chat_id, user_name)
            elif user_states.get(chat_id) == "awaiting_next" and text == "بعدی":
                user_states[chat_id] = handle_next(chat_id, user_name)
            elif user_states.get(chat_id) == "awaiting_choice":
                user_states[chat_id] = handle_choice(chat_id, text)
            elif user_states.get(chat_id, "").startswith("awaiting_subchoice|"):
                main_choice = user_states[chat_id].split("|")[1]
                user_states[chat_id] = handle_subchoice(chat_id, text, main_choice)
            elif user_states.get(chat_id, "").startswith("awaiting_confirm|"):
                _, main_choice, sub_choice = user_states[chat_id].split("|")
                user_states[chat_id] = handle_confirm(chat_id, text, main_choice, sub_choice)
            elif user_states.get(chat_id, "").startswith("awaiting_new_request|"):
                _, main_choice, sub_choice = user_states[chat_id].split("|")
                user_states[chat_id] = handle_new_request(chat_id, text, main_choice, sub_choice)
            elif user_states.get(chat_id, "").startswith("awaiting_contact|"):
                _, main_choice, sub_choice = user_states[chat_id].split("|")
                user_states[chat_id] = handle_contact(chat_id, text, main_choice, sub_choice)

            last_update_id = uid

        time.sleep(1)

if __name__ == "__main__":
    main_loop()
