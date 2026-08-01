import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="Әкімшілік істер реестрі", layout="wide")

# Google Sheets байланысы
conn = st.connection("gsheets", type=GSheetsConnection)

# Дизайн стилі
st.markdown("""
    <style>
    .main-header {
        font-size: 24px;
        font-weight: bold;
        color: #1E3A8A;
        margin-bottom: 20px;
    }
    .stButton>button {
        background-color: #1E3A8A;
        color: white;
        font-weight: bold;
        border-radius: 6px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">📋 Әкімшілік құқық бұзушылық туралы істердің реестрі</div>', unsafe_allow_html=True)

# Пайдаланушыны таңдау
st.sidebar.header("👤 Пайдаланушы")
executors_list = ["Т. Абжан", "М. Әсілхан", "Шангиева Ж.", "Басқа орындаушы"]
current_user = st.sidebar.selectbox("Орындаушыны таңдаңыз:", executors_list)

if current_user == "Басқа орындаушы":
    current_user = st.sidebar.text_input("Аты-жөніңізді енгізіңіз:")

tab1, tab2 = st.tabs(["📝 Жаңа жазба енгізу", "📊 Реестрді қарау"])

with tab1:
    st.subheader("Протокол мәліметтерін толтыру")
    
    with st.form("case_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            protocol_num = st.text_input("№ протокола*", placeholder="Мысалы: 70")
            protocol_date = st.date_input("Дата составления протокола*", datetime.today())
            reason = st.selectbox(
                "Поводы и основание*",
                ["пп. 1 п. 1 ст. 802", "пп. 2 п. 1 ст. 802", "пп. 3 п. 1 ст. 802", "Басқа"]
            )
            article = st.text_input("Статья*", placeholder="Мысалы: ч. 1 ст. 463")
            target_person = st.text_area(
                "Лицо, в отношении которого ведется производство*", 
                placeholder="Мекеме аты / ФИО, БИН/ИИН"
            )
            
        with col2:
            status = st.selectbox(
                "Статус*",
                ["Вынесено постановление Департамента", "Направлено в суд", "В производстве", "Прекращено"]
            )
            case_num_date = st.text_input("Номер дела и дата", placeholder="№7120-26-00-3/27086 от 29.07.2026")
            decision = st.text_area(
                "Принятое решение", 
                placeholder="С применением взыскания в виде штрафа в размере..."
            )
            executor = st.text_input("Исполнитель*", value=current_user)

        submitted = st.form_submit_button("💾 Онлайн кестеге сақтау")
        
        if submitted:
            if not protocol_num or not target_person or not executor:
                st.error("Міндетті өрістерді (*) толтырыңыз!")
            else:
                existing_data = conn.read(ttl=0)
                next_no = len(existing_data) + 1
                
                new_row = pd.DataFrame([{
                    "№": next_no,
                    "№ протокола": protocol_num,
                    "Дата составления протокола": protocol_date.strftime("%d.%m.%Y"),
                    "Поводы и основание": reason,
                    "Статья": article,
                    "Лицо, в отношении которого ведется производство по делу об административном правонарушении": target_person,
                    "Статус": status,
                    "Номер дела и дата": case_num_date,
                    "Принятое решение": decision,
                    "Исполнитель": executor,
                    "Дата внесения записи": datetime.now().strftime("%d.%m.%Y %H:%M")
                }])
                
                updated_df = pd.concat([existing_data, new_row], ignore_index=True)
                conn.update(data=updated_df)
                st.success(f"№{protocol_num} протоколы Google Sheets кестесіне сәтті сақталды!")

with tab2:
    st.subheader("Базадағы барлық жазбалар (Google Sheets)")
    data = conn.read(ttl=0)
    st.dataframe(data, use_container_width=True)