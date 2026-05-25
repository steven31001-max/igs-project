import streamlit as st
from database import init_db
from styles import GLOBAL_CSS

# 1. Global Page Configuration
st.set_page_config(
    page_title="Gaming Market Intelligence Pro",
    page_icon="🎲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inject CSS
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# 3. Initialize Database
init_db()

# 4. Multi-Page Navigation Setup
war_room_page = st.Page(
    "pages/1_🗺️_war_room.py", 
    title="戰情室", 
    icon="🗺️", 
    default=True
)

crawler_page = st.Page(
    "pages/2_🕷️_crawler.py", 
    title="爬蟲管理", 
    icon="🕷️"
)

pg = st.navigation([war_room_page, crawler_page])
pg.run()
