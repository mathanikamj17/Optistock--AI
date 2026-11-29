import streamlit as st

st.set_page_config(
    page_title="OptiStock AI Login",
    page_icon="🔐",
    layout="centered"
)

st.title("🔐 OptiStock AI")
st.subheader("Admin Login")

st.write("Login to access the inventory management system.")

with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    submitted = st.form_submit_button("Login")

    if submitted:
        if username == "admin" and password == "admin0117":
            st.session_state["logged_in"] = True
            st.success("Login successful!")
            st.switch_page("app.py")
        else:
            st.error("Invalid username or password.")

if st.session_state.get("logged_in", False):
    st.info("You are already logged in.")