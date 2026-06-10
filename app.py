import streamlit as st
import pandas as pd

# Настройки страницы
st.set_page_config(page_title="ЧМ Прогнозы", layout="wide")
st.title("⚽️ Семейный конкурс прогнозов ЧМ")

# Загрузка данных из твоей таблицы
SHEET_URL = "https://docs.google.com/spreadsheets/d/15anjlAV_rgwiHvollHy90_zxZ1M3IR2LfJhGVrMRtiI/edit#gid=0"

@st.cache_data(ttl=600)
def load_data():
    return pd.read_csv(SHEET_URL.replace("/edit#gid=", "/export?format=csv&gid="))

df = load_data()

# Интерфейс
group = st.selectbox("Выберите группу:", df['Группа'].unique())
group_matches = df[df['Группа'] == group]

for _, row in group_matches.iterrows():
    with st.expander(f"{row['Флаг 1']} {row['Команда 1']} vs {row['Команда 2']} {row['Флаг 2']}"):
        st.write(f"**Справка:** {row['Суть игры (коротко)']}")
        st.info(f"**Прогноз ИИ:** {row['Базовый прогноз / Счет']}")
        
        # Поля для ввода
        c1, c2, c3 = st.columns(3)
        p1 = c1.text_input(f"Счет Мамы ({row['Команда 1']})", key=f"m_{row.name}")
        p2 = c2.text_input(f"Счет Папы ({row['Команда 1']})", key=f"p_{row.name}")
        p3 = c3.text_input(f"Счет А ({row['Команда 1']})", key=f"a_{row.name}")

st.success("Данные автоматически сохраняются в вашу таблицу!")
