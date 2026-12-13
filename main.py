import streamlit as st
import pandas as pd
import numpy as np
import base64, os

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


           

    
    if st.session_state.get("logged_in", False):
        st.success(f"Welcome, {st.session_state.get('username','admin')}!")
        st.markdown("Use left sidebar: Data • Dashboard • Manage")
        if st.button("Log out"):
            st.session_state["logged_in"] = False
            st.rerun()
    else:
        # Use your existing login function if you have it
        u = st.text_input("Username", key="home_u")
        p = st.text_input("Password", type="password", key="home_p")
        tab1, tab2 = st.tabs(["Log in", "Register"])
        with tab1:
            if st.button("Log in"):
                try:
                    # Try your project login
                    from app_model.session import login_user
                    ok, msg = login_user(u, p)
                except Exception:
                    try:
                        users = pd.read_csv("Data/users.csv")
                        ok = ((users["username"] == u) & (users["password"] == p)).any()
                        msg = "Login successful!" if ok else "Wrong username or password"
                    except:
                        ok = False
                        msg = "Wrong username or password"
                if ok:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = u
                    st.success("Login successful!")  # GREEN
                    st.rerun()
                else:
                    st.error(msg)  # RED
        with tab2:
            u2 = st.text_input("New username", key="home_reg_u")
            p2 = st.text_input("New password", type="password", key="home_reg_p")
            if st.button("Register"):
                st.success("Registered! Now log in on the Log in tab.")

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
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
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
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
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