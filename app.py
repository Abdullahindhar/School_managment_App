import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from utils import load_csv, add_student, add_teacher, predict_defaulter

# ---------- Page Config ----------
st.set_page_config(
    page_title="School Management System",
    page_icon="🏫",
    layout="wide"
)

# ---------- Sidebar Theme ----------
theme = st.sidebar.radio("🎨 Theme", ["Light", "Dark"])
if theme == "Dark":
    st.markdown("""
    <style>
    .reportview-container {background-color: #1e1e1e; color:white;}
    .stButton>button {background-color:#2e7d32; color:white;}
    .stTextInput>div>input {background-color:#2c2c2c; color:white;}
    .stNumberInput>div>input {background-color:#2c2c2c; color:white;}
    </style>
    """, unsafe_allow_html=True)

# ---------- Header ----------
st.markdown("<h1 style='text-align:center; color:#1f4e78;'>🏫 School Management System</h1><hr style='border:2px solid #1f4e78'>", unsafe_allow_html=True)

# ---------- Load Data ----------
students = load_csv("students.csv", ["ID","Name","Class","Attendance","LastPaid","TotalFee","Fine"])
teachers = load_csv("teachers.csv", ["ID","Name","Subjects"])
classes = load_csv("classes.csv", ["ID","ClassName"])

# ---------- Metric Card ----------
def metric_card(title, value, color="#1f4e78"):
    st.markdown(
        f"""
        <div style='padding:12px; border-radius:10px; background-color:{color}; color:white; text-align:center; margin-bottom:8px;'>
            <h5>{title}</h5>
            <h3>{value}</h3>
        </div>
        """, unsafe_allow_html=True
    )

# ---------- DASHBOARD ----------
st.subheader("📊 Dashboard")

col1, col2, col3 = st.columns(3)
metric_card("Total Students", len(students), color="#1f77b4")
metric_card("Total Teachers", len(teachers), color="#2ca02c")
metric_card("Total Classes", len(classes), color="#ff7f0e")

# ---------- Dashboard Buttons ----------
st.markdown("### Quick Actions")
btn_col1, btn_col2, btn_col3, btn_col4, btn_col5, btn_col6 = st.columns(6)
if btn_col1.button("➕ Add Student"):
    st.session_state['action'] = "add_student"
if btn_col2.button("📋 View Students"):
    st.session_state['action'] = "view_students"
if btn_col3.button("💰 Predict Defaulter"):
    st.session_state['action'] = "predict"
if btn_col4.button("➕ Add Teacher"):
    st.session_state['action'] = "add_teacher"
if btn_col5.button("📋 View Teachers"):
    st.session_state['action'] = "view_teachers"
if btn_col6.button("🔄 Refresh"):
    st.experimental_rerun()

# ---------- Recent Defaulters ----------
st.markdown("### Recent Fee Defaulters")
if not students.empty:
    students["PaymentRatio"] = students["LastPaid"]/students["TotalFee"]
    defaulters = students[students["PaymentRatio"]<0.8]
    on_time = students[students["PaymentRatio"]>=0.8]

    if not defaulters.empty:
        st.dataframe(
            defaulters[["ID","Name","Class","Attendance","LastPaid","TotalFee","Fine"]].style
            .set_properties(**{'background-color':'#fefefe','color':'black'})
            .set_table_styles([{'selector':'tr:hover','props':[('background-color','#d3e0ea')]}])
        )
    else:
        st.success("🎉 No defaulters!")

    # ---------- Charts ----------
    st.markdown("### Fee Payment Status")
    fig1, ax1 = plt.subplots()
    ax1.pie([len(defaulters), len(on_time)], labels=["Defaulters","On-Time"], autopct='%1.1f%%', colors=['#d32f2f','#2ca02c'], startangle=90)
    ax1.axis('equal')
    st.pyplot(fig1, clear_figure=True)

    st.markdown("### Class-wise Student Count")
    class_counts = students['Class'].value_counts()
    fig2, ax2 = plt.subplots()
    sns.barplot(x=class_counts.index, y=class_counts.values, palette='viridis', ax=ax2)
    ax2.set_xlabel("Class")
    ax2.set_ylabel("Number of Students")
    st.pyplot(fig2, clear_figure=True)

    st.markdown("### Average Attendance per Class")
    attendance_avg = students.groupby("Class")["Attendance"].mean()
    fig3, ax3 = plt.subplots()
    sns.lineplot(x=attendance_avg.index, y=attendance_avg.values, marker='o', ax=ax3)
    ax3.set_xlabel("Class")
    ax3.set_ylabel("Average Attendance (%)")
    st.pyplot(fig3, clear_figure=True)
else:
    st.info("No students data available")

# ---------- Handle Quick Actions ----------
action = st.session_state.get('action', None)

# ---------- ADD STUDENT ----------
if action=="add_student":
    st.subheader("➕ Add New Student")
    with st.form("student_form", clear_on_submit=True):
        name = st.text_input("Name")
        class_name = st.text_input("Class")
        attendance = st.number_input("Attendance (%)", min_value=0, max_value=100)
        last_paid = st.number_input("Last Month Paid")
        total_fee = st.number_input("Total Fee")
        fine = st.number_input("Fine")
        submit = st.form_submit_button("Add Student")
        if submit:
            add_student(name, class_name, attendance, last_paid, total_fee, fine)
            st.success(f"Student {name} added!")

# ---------- VIEW STUDENTS ----------
elif action=="view_students":
    st.subheader("📋 All Students")
    if not students.empty:
        st.dataframe(
            students.style
            .set_properties(**{'background-color':'#fefefe','color':'black'})
            .set_table_styles([{'selector':'tr:hover','props':[('background-color','#cce6ff')]}])
        )
    else:
        st.info("No students data available")

# ---------- PREDICT DEFUALTER ----------
elif action=="predict":
    st.subheader("💰 Predict Fee Defaulter")
    with st.form("predict_form"):
        attendance = st.number_input("Attendance (%)", min_value=0, max_value=100)
        last_paid = st.number_input("Last Month Paid")
        total_fee = st.number_input("Total Fee")
        submit = st.form_submit_button("Predict")
        if submit:
            result = predict_defaulter(attendance, last_paid, total_fee)
            color = "#d32f2f" if "Defaulter" in result else "#2ca02c"
            st.markdown(f"<h2 style='color:{color}; text-align:center;'>{result}</h2>", unsafe_allow_html=True)

# ---------- ADD TEACHER ----------
elif action=="add_teacher":
    st.subheader("➕ Add New Teacher")
    with st.form("teacher_form", clear_on_submit=True):
        name = st.text_input("Teacher Name")
        subjects = st.text_input("Subjects (comma separated)")
        submit = st.form_submit_button("Add Teacher")
        if submit:
            add_teacher(name, subjects)
            st.success(f"Teacher {name} added!")

# ---------- VIEW TEACHERS ----------
elif action=="view_teachers":
    st.subheader("📋 All Teachers")
    if not teachers.empty:
        st.dataframe(
            teachers.style
            .set_properties(**{'background-color':'#fefefe','color':'black'})
            .set_table_styles([{'selector':'tr:hover','props':[('background-color','#cce6ff')]}])
        )
    else:
        st.info("No teacher data available")
