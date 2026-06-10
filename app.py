import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# Настройки страницы
st.set_page_config(
    page_title="ЧМ Прогнозы",
    layout="wide"
)

st.title("⚽ Семейный конкурс прогнозов ЧМ")

# Прямая ссылка на CSV
CSV_URL = "https://docs.google.com/spreadsheets/d/15anjlAV_rgwiHvollHy90_zxZ1M3IR2LfJhGVrMRtiI/export?format=csv"


@st.cache_data(ttl=600)
def load_data():
    return pd.read_csv(CSV_URL)


try:
    df = load_data()

except Exception as e:
    st.error(f"Ошибка загрузки таблицы: {e}")
    st.stop()

@st.cache_resource
def connect_to_gsheet():

    st.write(st.secrets["gcp_service_account"]["client_email"])

    key = st.secrets["gcp_service_account"]["private_key"]

    st.write("Начало ключа:")
    st.code(key[:40])

    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=scope
    )

    return gspread.authorize(creds)

# Показываем колонки для диагностики
with st.expander("Диагностика"):
    st.write("Колонки в таблице:")
    st.write(df.columns.tolist())


# Проверяем наличие обязательных столбцов
required_columns = [
    "Группа",
    "Команда 1",
    "Флаг 1",
    "Команда 2",
    "Флаг 2",
    "Базовый прогноз / Счет"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error(
        f"В таблице отсутствуют столбцы: {', '.join(missing)}"
    )
    st.stop()


# Выбор группы
group = st.selectbox(
    "Выберите группу:",
    sorted(df["Группа"].dropna().unique())
)

group_matches = df[df["Группа"] == group]

# Отображение матчей
for idx, row in group_matches.iterrows():

    title = (
        f"{row['Флаг 1']} "
        f"{row['Команда 1']} vs "
        f"{row['Команда 2']} "
        f"{row['Флаг 2']}"
    )

    with st.expander(title):

        if "Суть игры (коротко)" in df.columns:
            st.write(
                f"**Суть игры:** "
                f"{row['Суть игры (коротко)']}"
            )

        st.info(
            f"Прогноз ИИ: "
            f"{row['Базовый прогноз / Счет']}"
        )

        col1, col2, col3 = st.columns(3)

        col1.text_input(
            "Прогноз Мамы",
            key=f"mama_{idx}"
        )

        col2.text_input(
            "Прогноз Папы",
            key=f"papa_{idx}"
        )

        col3.text_input(
            "Ваш прогноз",
            key=f"user_{idx}"
        )
try:
    st.write("Secrets найдены:", "gcp_service_account" in st.secrets)
except Exception as e:
    st.error(f"Ошибка secrets: {e}")

if st.button("Сохранить тестовую запись"):

    try:
        client = connect_to_gsheet()

        sheet = client.open_by_key(
            "15anjlAV_rgwiHvollHy90_zxZ1M3IR2LfJhGVrMRtiI"
        )

        worksheet = sheet.worksheet("Прогнозы")

        worksheet.append_row([
            "Алексей",
            "Тестовый матч",
            "2:1",
            str(datetime.now())
        ])

        st.success("Тестовая запись сохранена!")

    except Exception as e:
        st.error(f"Ошибка записи: {e}")

st.success("Таблица успешно загружена.")
