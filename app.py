import streamlit as st
import pandas as pd
import plotly.express as px
import google.generativeai as genai
import speech_recognition as sr
import sqlite3
import math
import os

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="AI-Driven Train Induction & Scheduling (KMRL)",
    layout="wide"
)

st.title("🚆 AI-Driven Train Induction & Scheduling (KMRL)")
st.caption("Ticket Booking • Demand Prediction • Train Induction • Scheduling • AI Assistant")

# --------------------------------------------------
# DATABASE (SQLite)
# --------------------------------------------------
DB_PATH = "kmrl.db"

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS passenger_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT,
            time_slot TEXT,
            passenger_count INTEGER
        )
    """)
    conn.commit()
    conn.close()

def insert_data(station, time_slot, passengers):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO passenger_data (station, time_slot, passenger_count)
        VALUES (?, ?, ?)
    """, (station, time_slot, passengers))
    conn.commit()
    conn.close()

def load_data():
    conn = get_conn()
    df = pd.read_sql("SELECT station, time_slot, passenger_count FROM passenger_data", conn)
    conn.close()
    return df

init_db()
data = load_data()

# --------------------------------------------------
# GEMINI CONFIG
# --------------------------------------------------
genai.configure(api_key=os.getenv("AIzaSyCiNmk5vA7wf28B1lcPWuSwcxTDfIi1lfQ"))
model = genai.GenerativeModel("gemini-2.5-flash")

def ai_answer(question, df):
    summary = "No data yet." if df.empty else df.describe(include="all").to_string()
    prompt = f"""
You are an AI assistant for Kochi Metro Rail Limited (KMRL).

Passenger data summary:
{summary}

User question:
{question}

Give a clear and simple answer.
"""
    return model.generate_content(prompt).text

# --------------------------------------------------
# METRO LOGIC (REALISTIC)
# --------------------------------------------------
TRAIN_CAPACITY = 900  # per hour per train

def demand_level(p):
    if p > 800:
        return "High"
    elif p > 300:
        return "Medium"
    return "Low"

def trains_required(p):
    return max(1, math.ceil(p / TRAIN_CAPACITY))

def time_type(slot):
    if slot in ["07:00-10:00", "18:00-21:00"]:
        return "Peak"
    elif slot in ["09:00-12:00", "15:00-18:00"]:
        return "Normal"
    return "Off-Peak"

def headway(tt):
    return 5 if tt == "Peak" else 10 if tt == "Normal" else 15

# --------------------------------------------------
# TABS
# --------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎟️ Ticket Booking",
    "📊 Demand Prediction",
    "🚆 Train Induction",
    "⏱️ Scheduling & Headway",
    "🤖 AI Chatbot & Voice"
])

# --------------------------------------------------
# TAB 1: TICKET BOOKING
# --------------------------------------------------
with tab1:
    st.subheader("🎟️ Passenger Ticket Booking")

    stations = [
        "Aluva","Pulinchodu","Companypady","Ambattukavu","Muttom",
        "Kalamassery","Edappally","Kaloor","MG Road",
        "Maharajas","Kadavanthra","Vyttila"
    ]

    slots = [
        "07:00-10:00","09:00-12:00","12:00-15:00",
        "15:00-18:00","18:00-21:00"
    ]

    with st.form("booking"):
        s = st.selectbox("Station", stations)
        t = st.selectbox("Time Slot", slots)
        p = st.number_input("Passengers", min_value=1, step=1)
        ok = st.form_submit_button("Book")

        if ok:
            insert_data(s, t, p)
            st.success("✅ Ticket booked successfully")

    data = load_data()

# --------------------------------------------------
# TAB 2: DEMAND
# --------------------------------------------------
with tab2:
    st.subheader("📊 Passenger Demand")

    if data.empty:
        st.warning("No data yet")
    else:
        demand_df = data.copy()
        demand_df["Demand"] = demand_df["passenger_count"].apply(demand_level)

        st.dataframe(demand_df)

        fig = px.bar(
            demand_df,
            x="station",
            y="passenger_count",
            color="Demand",
            title="Passenger Demand by Station"
        )
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TAB 3: TRAIN INDUCTION (FIXED CHART)
# --------------------------------------------------
with tab3:
    st.subheader("🚆 Train Induction")

    if not data.empty:
        induction_df = demand_df.copy()
        induction_df["Trains Required"] = induction_df["passenger_count"].apply(trains_required)

        st.dataframe(induction_df)

        fig = px.bar(
            induction_df,
            x="station",
            y="Trains Required",
            title="Train Requirement per Station"
        )
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TAB 4: SCHEDULING (FIXED CHART)
# --------------------------------------------------
with tab4:
    st.subheader("⏱️ Scheduling & Headway")

    if not data.empty:
        schedule_df = induction_df.copy()
        schedule_df["Time Type"] = schedule_df["time_slot"].apply(time_type)
        schedule_df["Headway (min)"] = schedule_df["Time Type"].apply(headway)

        st.dataframe(schedule_df)

        fig = px.bar(
            schedule_df,
            x="station",
            y="Headway (min)",
            color="Time Type",
            title="Metro Headway Plan"
        )
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TAB 5: AI CHATBOT + LIVE VOICE
# --------------------------------------------------
with tab5:
    st.subheader("🤖 AI Chatbot & 🎙️ Live Voice")

    col1, col2 = st.columns(2)

    with col1:
        q = st.text_input("Ask about demand, trains, scheduling")
        if st.button("Ask AI"):
            if q:
                st.success(ai_answer(q, data))

    with col2:
        if st.button("🎙️ Start Voice"):
            r = sr.Recognizer()
            try:
                with sr.Microphone() as src:
                    st.info("Listening...")
                    audio = r.listen(src, timeout=5)
                text = r.recognize_google(audio)
                st.write("You said:", text)
                st.success(ai_answer(text, data))
            except Exception as e:
                st.error("Voice recognition failed")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("---")
st.success("✅ AI-Driven Metro Decision Support System (Database + Analytics + AI)")
