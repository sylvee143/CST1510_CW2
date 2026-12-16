import streamlit as st
import pandas as pd
import numpy as np
import base64, os
from pathlib import Path

# Stop browser remembering usernames - lecture requirement
st.markdown("""
<script>
const inputs = window.parent.document.querySelectorAll('input');
inputs.forEach(i => {
  i.setAttribute('autocomplete', 'off');
  i.setAttribute('autocorrect', 'off');
});
</script>
""", unsafe_allow_html=True)

st.set_page_config(page_title="CST1510 Data App", layout="wide")

# --- Black + Gold theme ---
st.markdown("""
<style>
.stApp { background-color: #0B0B0F; }
h1, h2, h3 { color: #FFFDD0 !important; }
[data-testid="stSidebar"] { background-color: #0B0B0F !important; border-right: 1px solid #D4AF37; }
/* Earth circle login card on the right */
.earth-login {
    background: rgba(11,11,15,0.85);
    border: 1px solid rgba(212,175,55,0.6);
    border-radius: 20px;
    width: 420px;
    height: auto;
    ...
}
.stButton > button { background-color: #D4AF37 !important; color: black !important; border-radius: 20px !important; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 style="color:#FFFDD0; text-align:center; font-size:34px; white-space:nowrap; margin:0;">CST1510 Data App</h1>', unsafe_allow_html=True)

# --- Real data for map ---
try:
    from app_model.db import connect_database
    from app_model.records import get_all_records
    conn = connect_database()
    df = get_all_records(conn)
    conn.close()
except Exception:
    df = pd.DataFrame({
        "latitude": [-20.16, 35.68, -2.5, 37.7],
        "longitude": [57.5, 139.69, 118.0, -122.4],
        "place": ["Mauritius", "Japan", "Indonesia", "California"]
    })


           

# --- background image ---
with open("background.jpg", "rb") as f:
    bg = base64.b64encode(f.read()).decode()

st.markdown(f"""
<style>
.stApp {{
    background-image: url("data:image/jpg;base64,{bg}");
    background-size: 100% 100% !important;
    background-position: center;
    background-attachment: fixed;
}}
.stApp::before {{
    content: "";
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.65);
    z-index: 0;
}}
section[data-testid="stSidebar"] {{
    background: rgba(0,0,0,0.55) !important;
    z-index: 1 !important;
}}
section[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}

.block-container {{
    position: relative;
    z-index: 1;
    background: rgba(11,11,15,0.85) !important;
    border: 1px solid rgba(212,175,55,0.6) !important;
    border-radius: 20px !important;
    width: 420px !important;
    height: auto !important;
    min-height: 480px !important;
    max-width: 420px !important;
    padding: 30px 35px !important;
    margin-top: 40px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    text-align: center;
    box-shadow: 0 20px 50px rgba(0,0,0,0.5);
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}}
h1 {{
    color: #FFFDD0 !important;
    text-align: center;
    font-size: 34px !important;
    white-space: nowrap !important;
    margin: 0 !important;
}}
.stButton > button {{
    background-color: #D4AF37 !important;
    color: black !important;
    border-radius: 20px !important;
    width: 100%;
}}
</style>
""", unsafe_allow_html=True)

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

init_session()

conn = connect_database()
create_user_table(conn)
from app_model.records import count_records, load_csv

try:
    n = count_records(conn)
except Exception:
    n = 0

if n == 0:
    csv_path = Path(__file__).parent / "raw.csv"
    if csv_path.exists():
        load_csv(conn, csv_path)


import pandas as pd
import numpy as np
from app_model.records import get_all_records

try:
    df = get_all_records(conn)
except Exception:
    df = pd.DataFrame({"latitude": [-20.16, 35.68, -2.5], "longitude": [57.5, 139.69, 118.0]})



if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Login ID", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)
    with register_tab:
        new_name = st.text_input("Choose a Login ID", key="register_username")
        new_password = st.text_input("Choose a password (8+ characters)", type="password", key="register_password")

        # --- Password requirements + Strength meter ---
        st.caption("Password must be 8+ characters, with a number and a capital letter.")
        import re
        score = 0
        if len(new_password) >= 8:
            score += 1
        if re.search(r"[A-Z]", new_password):
            score += 1
        if re.search(r"[0-9]", new_password):
            score += 1
        if re.search(r"[!@#$%^&*]", new_password):
            score += 1

        if new_password == "":
            st.write("")
        elif score <= 1:
            st.markdown("**Strength: Weak** 🔴")
            st.progress(25)
        elif score == 2:
            st.markdown("**Strength: Medium** 🟡")
            st.progress(50)
        elif score == 3:
            st.markdown("**Strength: Strong** 🟢")
            st.progress(75)
        else:
            st.markdown("**Strength: Very Strong** 🟢🟢")
            st.progress(100)

        confirm = st.text_input("Confirm password", type="password", key="register_confirm")
        registered = st.button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)
                conn.close()