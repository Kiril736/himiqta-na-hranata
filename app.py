# app.py

import streamlit as st
import easyocr
import numpy as np
from PIL import Image
import re

# -----------------------------------
# Настройки на страницата
# -----------------------------------

st.set_page_config(
    page_title="OCR Етикет + Вредни съставки",
    page_icon="🧪",
    layout="centered"
)

st.title("🧪 OCR етикет + вредни съставки + алтернатива")

st.write("""
Качи снимка на хранителен етикет и приложението ще:
- разпознае текста с AI (EasyOCR)
- открие E-кодове
- покаже рискови съставки
- предложи алтернативи
""")

# -----------------------------------
# Вредни E-кодове
# -----------------------------------

harmful_e_numbers = {
    "E250": "Натриев нитрит – възможен риск при прекомерна консумация",
    "E407": "Карагенан – възможни храносмилателни проблеми",
    "E450": "Дифосфати – могат да повлияят на бъбреците",
    "E621": "Мононатриев глутамат – възможно главоболие",
    "E952": "Цикламат – изкуствен подсладител",
    "E471": "Емулгатор",
    "E472": "Емулгатор",
    "E330": "Лимонена киселина – може да дразни емайла",
    "E300": "Аскорбинова киселина – в големи количества дразни стомаха",
    "E262": "Натриев ацетат"
}

# -----------------------------------
# Ключови думи
# -----------------------------------

ingredient_warnings = {
    "палмово масло": "Палмовото масло често е силно преработено",
    "консерван": "Консервантите могат да съдържат нитрати или сулфити",
    "фосфат": "Фосфатите могат да влияят негативно на бъбреците",
    "лактоза": "Лактозата може да причини дискомфорт при непоносимост",
    "подсладител": "Изкуствените подсладители трябва да се ограничават",
    "оцветител": "Някои оцветители могат да причинят алергии"
}

# -----------------------------------
# Алтернативи
# -----------------------------------

alternatives = {
    "колбас": [
        "Печено пилешко филе",
        "Домашно приготвено месо",
        "Яйца със зеленчуци"
    ],
    "чипс": [
        "Печени картофи",
        "Ядки",
        "Домашен пуканки"
    ],
    "газирано": [
        "Минерална вода",
        "Домашна лимонада",
        "Чай без захар"
    ]
}

# -----------------------------------
# Качване на снимка
# -----------------------------------

uploaded_file = st.file_uploader(
    "📷 Качи изображение на етикет:",
    type=["png", "jpg", "jpeg"]
)

camera_image = st.camera_input("📸 Или направи снимка")

image_source = None

if uploaded_file:
    image_source = uploaded_file

elif camera_image:
    image_source = camera_image

# -----------------------------------
# OCR обработка
# -----------------------------------

if image_source:

    image = Image.open(image_source)

    st.image(image, caption="Качено изображение", use_container_width=True)

    with st.spinner("🔍 AI анализира етикета..."):

        reader = easyocr.Reader(['bg', 'en'])

        image_np = np.array(image)

        results = reader.readtext(image_np, detail=0)

        extracted_text = " ".join(results)

    st.subheader("📄 Разпознат текст")

    st.text_area(
        "",
        extracted_text,
        height=250
    )

    # -----------------------------------
    # Търсене на E-кодове
    # -----------------------------------

    st.subheader("🧪 Открити вредни съставки (E-кодове)")

    found_e_numbers = []

    text_upper = extracted_text.upper()

    for e_code, description in harmful_e_numbers.items():

        if e_code in text_upper:
            found_e_numbers.append((e_code, description))

    if found_e_numbers:

        for code, desc in found_e_numbers:
            st.error(f"{code} → {desc}")

    else:
        st.success("✅ Няма открити E-номера.")

    # -----------------------------------
    # Засечени думи
    # -----------------------------------

    st.subheader("🧬 Засечени съставки (по дума)")

    found_keywords = False

    text_lower = extracted_text.lower()

    for keyword, warning in ingredient_warnings.items():

        if keyword in text_lower:

            st.warning(f"{keyword} → {warning}")
            found_keywords = True

    if not found_keywords:
        st.success("✅ Няма открити рискови ключови думи.")

    # -----------------------------------
    # Алтернативи
    # -----------------------------------

    st.subheader("🥗 По-здравословни алтернативи")

    shown = False

    if "луканка" in text_lower or "шунка" in text_lower or "колбас" in text_lower:

        st.info("Вместо колбас:")
        for item in alternatives["колбас"]:
            st.write(f"• {item}")

        shown = True

    if "чипс" in text_lower:

        st.info("Вместо чипс:")
        for item in alternatives["чипс"]:
            st.write(f"• {item}")

        shown = True

    if "газирано" in text_lower:

        st.info("Вместо газирани напитки:")
        for item in alternatives["газирано"]:
            st.write(f"• {item}")

        shown = True

    if not shown:
        st.write("Няма предложени алтернативи.")

    # -----------------------------------
    # Генериране на отчет
    # -----------------------------------

    st.subheader("📥 Генериран отчет")

    report = f"""
РАЗПОЗНАТ ТЕКСТ:
{extracted_text}

--------------------------------

ОТКРИТИ E-КОДОВЕ:
"""

    if found_e_numbers:
        for code, desc in found_e_numbers:
            report += f"\n{code} - {desc}"

    else:
        report += "\nНяма открити E-кодове."

    report += "\n\n--------------------------------\n"
    report += "ЗАСЕЧЕНИ СЪСТАВКИ:\n"

    for keyword, warning in ingredient_warnings.items():

        if keyword in text_lower:
            report += f"\n{keyword} - {warning}"

    st.download_button(
        label="⬇️ Изтегли отчет като TXT",
        data=report,
        file_name="food_report.txt",
        mime="text/plain"
    )

# -----------------------------------
# Footer
# -----------------------------------

st.markdown("---")

st.caption("""
Проект: Химия на храните + Изкуствен интелект  
Технологии: Python, Streamlit, EasyOCR
""")
