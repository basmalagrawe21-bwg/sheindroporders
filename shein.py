import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import pandas as pd
import urllib.parse
import json

# ---------------- Google Auth from Secrets ----------------
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

# إنشاء ملف مؤقت من Secrets
if st.secrets.get("SERVICE_ACCOUNT_JSON"):
    service_account_info = json.loads(st.secrets["SERVICE_ACCOUNT_JSON"])
    with open("service_account.json", "w") as f:
        json.dump(service_account_info, f)

creds = Credentials.from_service_account_file(
    "service_account.json",
    scopes=scope
)

client = gspread.authorize(creds)
sheet = client.open("Sheindrop Orders").sheet1


# ---------------- Page ----------------
st.set_page_config(page_title="Sheindrop Orders App", layout="centered")

# ---------------- Language ----------------
lang = st.sidebar.selectbox("Language / اللغة", ["Arabic", "English"])

texts = {
    "Arabic": {
        "title": "نظام طلبات Sheindrop - الكويت",
        "header": "سجّل بياناتك لإتمام الطلب",
        "name": "الاسم الكامل",
        "phone": "رقم الهاتف",
        "address": "عنوان التوصيل",
        "cart_link": "رابط حقيبة Shein",
        "price": "المبلغ الكلي (دينار كويتي)",
        "payment": "طريقة الدفع",
        "upload": "ارفع صورة التحويل",
        "submit": "إرسال الطلب الآن",
        "success": "تم حفظ طلبك بنجاح!",
        "whatsapp_btn": "أرسل الطلب عبر WhatsApp",
        "required": "يرجى ملء جميع البيانات المطلوبة."
    },
    "English": {
        "title": "Sheindrop Orders - Kuwait",
        "header": "Register your details to place order",
        "name": "Full Name",
        "phone": "Phone Number",
        "address": "Delivery Address",
        "cart_link": "Shein Cart Link",
        "price": "Total Amount (KWD)",
        "payment": "Payment Method",
        "upload": "Upload payment screenshot",
        "submit": "Submit Order",
        "success": "Your order has been saved successfully!",
        "whatsapp_btn": "Send Order via WhatsApp",
        "required": "Please fill all required data."
    }
}

T = texts[lang]

st.title(T["title"])

# ---------------- Order Form ----------------
with st.form("order_form"):
    st.subheader(T["header"])

    name = st.text_input(T["name"])
    phone = st.text_input(T["phone"])
    address = st.text_area(T["address"])
    cart_link = st.text_input(T["cart_link"])
    total_price = st.number_input(T["price"], min_value=0.0, step=0.1)

    payment = st.selectbox(
        T["payment"],
        ["Wompi / ومض 98923220", "KNET", "PayPal"]
    )

    payment_image = None
    if "ومض" in payment:
        payment_image = st.file_uploader(T["upload"], type=["png", "jpg", "jpeg"])

    submitted = st.form_submit_button(T["submit"])

    if submitted:
        if name and phone and cart_link:
            # حفظ البيانات في الشيت
            sheet.append_row([
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                name,
                phone,
                address,
                cart_link,
                total_price,
                payment
            ])

            st.success(T["success"])

            # رسالة واتساب
            whatsapp_number = "96598923220"

            if lang == "Arabic":
                message = f"طلب جديد:\nالاسم: {name}\nالهاتف: {phone}\nالعنوان: {address}\nالمبلغ: {total_price} KWD\nالدفع: {payment}"
            else:
                message = f"New Order:\nName: {name}\nPhone: {phone}\nAddress: {address}\nAmount: {total_price} KWD\nPayment: {payment}"

            encoded_message = urllib.parse.quote(message)
            whatsapp_url = f"https://wa.me/{whatsapp_number}?text={encoded_message}"

            st.markdown(
                f"<a href='{whatsapp_url}' target='_blank' "
                f"style='display:block;text-align:center;"
                f"background-color:#25D366;color:white;"
                f"font-size:22px;padding:15px;border-radius:10px;"
                f"text-decoration:none'>{T['whatsapp_btn']}</a>",
                unsafe_allow_html=True
            )
        else:
            st.warning(T["required"])


# ---------------- Admin Dashboard ----------------
st.sidebar.markdown("---")
if st.sidebar.button("Admin Login"):
    pw = st.sidebar.text_input("Password", type="password")

    if pw == st.secrets.get("ADMIN_PASSWORD"):
        data = sheet.get_all_records()
        df = pd.DataFrame(data)
        st.subheader("لوحة تحكم المدير - الطلبات")
        st.dataframe(df)
