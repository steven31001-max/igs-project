import streamlit as st
import pandas as pd
from datetime import datetime
from database import (
    init_db, 
    add_crawler_target, 
    insert_manual_intelligence, 
    get_intelligence_by_state,
    upsert_scraped_intelligence,
    get_active_states
)
from intelligence_pipeline import fetch_markdown_from_url, analyze_with_gemini

# 1. Page Configuration
st.set_page_config(
    page_title="Gaming Intelligence Pro",
    page_icon="📱",
    layout="wide"
)

# 2. Initialize Database
init_db()

# --- iOS Style CSS ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #000000;
        color: #FFFFFF;
    }
    
    /* iPhone Card Style */
    .ios-card {
        background: rgba(28, 28, 30, 0.8);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
    }
    
    /* Control Center Tile */
    .control-tile {
        background: #2C2C2E;
        border-radius: 18px;
        padding: 25px;
        text-align: center;
        cursor: pointer;
        transition: transform 0.2s, background 0.2s;
        border: none;
        width: 100%;
        color: white;
        font-weight: 600;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 10px;
    }
    
    .control-tile:hover {
        background: #3A3A3C;
        transform: scale(0.98);
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        height: 40px;
        white-space: pre;
        background-color: #1C1C1E;
        border-radius: 10px;
        color: white;
        border: none;
        padding: 0 20px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #007AFF !important;
    }
    
    /* Hide top padding */
    .block-container {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# 3. Session State for UI Toggles
if 'ui_mode' not in st.session_state:
    st.session_state.ui_mode = "DASHBOARD" # DASHBOARD, CRAWLER, MANUAL

# --- Top Navigation / Header ---
col_h1, col_h2 = st.columns([2, 1])
with col_h1:
    st.title("🎲 Gaming Intelligence")
    st.caption("AI-Powered Global Market Dashboard")

with col_h2:
    # iPhone Home Screen Style Buttons
    c1, c2, c3 = st.columns(3)
    if c1.button("🏠"): st.session_state.ui_mode = "DASHBOARD"
    if c2.button("🕷️"): st.session_state.ui_mode = "CRAWLER"
    if c3.button("✍️"): st.session_state.ui_mode = "MANUAL"

st.markdown("---")

# --- Configuration Center (Conditional Display) ---
if st.session_state.ui_mode == "CRAWLER":
    with st.container():
        st.markdown('<div class="ios-card">', unsafe_allow_html=True)
        st.subheader("🕷️ 自動爬蟲配置")
        col_c1, col_c2 = st.columns(2)
        
        with col_c1:
            c_url = st.text_input("目標 URL", placeholder="https://")
            c_prompt = st.text_area("AI 擷取指令", placeholder="分析該網頁中的博弈相關情資...")
            
        with col_c2:
            st.write("🕒 執行排程設定")
            t_col1, t_col2, t_col3, t_col4 = st.columns(4)
            y = t_col1.selectbox("年", ["2026", "2027"])
            m = t_col2.selectbox("月", [f"{i}月" for i in range(1, 13)])
            d = t_col3.selectbox("日", [f"{i}日" for i in range(1, 32)])
            f = t_col4.selectbox("頻率", ["單次", "每日", "每週"])
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚀 執行 AI 測試抓取", use_container_width=True):
                if c_url and c_prompt:
                    with st.spinner("AI 正在解析網頁內容..."):
                        markdown = fetch_markdown_from_url(c_url)
                        result = analyze_with_gemini(markdown, c_prompt)
                        if "error" in result:
                            st.error(result["error"])
                        else:
                            upsert_scraped_intelligence(
                                state=result["state"],
                                category=result["category"],
                                title=result["title"],
                                content=result["content"],
                                source_url=c_url
                            )
                            st.success("AI 情資已入庫")
                            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.ui_mode == "MANUAL":
    with st.container():
        st.markdown('<div class="ios-card">', unsafe_allow_html=True)
        st.subheader("✍️ 手動情報輸入")
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            m_state = st.selectbox("所屬州別", ["WI", "NY", "NV", "FEDERAL"])
            m_cat = st.selectbox("分類", ["市場資訊", "法規資訊", "競品動態"])
        with col_m2:
            m_title = st.text_input("標題")
            m_url = st.text_input("來源網址 (選填)")
        
        m_content = st.text_area("內容細節")
        if st.button("📥 安全存入戰情室", use_container_width=True):
            insert_manual_intelligence(m_state, m_cat, m_title, m_content, m_url)
            st.success("手動情資已受保護並存入")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# --- Dashboard Content ---
active_states = get_active_states()

# 4. Interactive Map (Show only if relevant states have data)
target_states = ["WI", "NY", "NV"]
show_map = any(s in active_states for s in target_states)

if show_map:
    st.subheader("📍 全美戰情地圖")
    # Dynamic SVG Logic: Only highlight states that have data
    wi_fill = "#ff4b4b" if "WI" in active_states else "#333"
    ny_fill = "#00d4ff" if "NY" in active_states else "#333"
    nv_fill = "#ffaa00" if "NV" in active_states else "#333"
    
    MAP_SVG = f"""
    <svg viewBox="0 0 1000 400" xmlns="http://www.w3.org/2000/svg" style="background-color: #1c1c1e; border-radius: 20px; border: 1px solid rgba(255,255,255,0.1);">
      <rect x="0" y="0" width="1000" height="400" fill="#1c1c1e"/>
      <path d="M50,50 L950,50 L950,350 L50,350 Z" fill="#2c2c2e" rx="10"/> <!-- Placeholder Map Shape -->
      <text x="400" y="200" fill="#444" font-size="20">MAP DATA ACTIVE</text>
      
      <!-- WI -->
      <rect x="680" y="100" width="40" height="40" fill="{wi_fill}" rx="8">
        {"<animate attributeName='opacity' values='0.6;1;0.6' dur='2s' repeatCount='indefinite' />" if wi_fill != "#333" else ""}
      </rect>
      <text x="688" y="90" fill="{wi_fill if wi_fill != '#333' else '#666'}" font-size="12">WI</text>
      
      <!-- NY -->
      <rect x="850" y="120" width="40" height="40" fill="{ny_fill}" rx="8">
        {"<animate attributeName='opacity' values='0.6;1;0.6' dur='2.5s' repeatCount='indefinite' />" if ny_fill != "#333" else ""}
      </rect>
      <text x="858" y="110" fill="{ny_fill if ny_fill != '#333' else '#666'}" font-size="12">NY</text>
      
      <!-- NV -->
      <rect x="150" y="200" width="40" height="40" fill="{nv_fill}" rx="8">
        {"<animate attributeName='opacity' values='0.6;1;0.6' dur='3s' repeatCount='indefinite' />" if nv_fill != "#333" else ""}
      </rect>
      <text x="158" y="190" fill="{nv_fill if nv_fill != '#333' else '#666'}" font-size="12">NV</text>
    </svg>
    """
    st.markdown(MAP_SVG, unsafe_allow_html=True)
    st.markdown("---")

# 5. Data Tabs
if not active_states:
    st.info("👋 歡迎來到戰情室！目前尚無情資，請點擊右上角的 🕷️ 或 ✍️ 開始建立。")
else:
    # Only show tabs for states that have data
    state_display_map = {"WI": "🧀 WI", "NY": "🗽 NY", "NV": "🎲 NV", "FEDERAL": "🇺🇸 FEDERAL", "Unknown": "❓ Unknown"}
    available_tabs = [state_display_map.get(s, s) for s in active_states if s in state_display_map]
    
    if available_tabs:
        tabs = st.tabs(available_tabs)
        for i, state_code in enumerate([s for s in active_states if s in state_display_map]):
            with tabs[i]:
                items = get_intelligence_by_state(state_code)
                col1, col2, col3 = st.columns(3)
                
                with col1: st.markdown("#### 📈 市場")
                with col2: st.markdown("#### ⚖️ 法規")
                with col3: st.markdown("#### 🤺 競品")
                
                cats = {"市場資訊": col1, "法規資訊": col2, "競品動態": col3}
                for item in items:
                    target_col = cats.get(item.category, col1)
                    with target_col:
                        border = "#007AFF" if item.source_type == 'crawler' else "#8E8E93"
                        st.markdown(f"""
                        <div class="ios-card" style="border-left: 5px solid {border}; padding: 15px;">
                            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                                <span style="font-size: 0.7em; color: {border}; font-weight: bold;">{item.source_type.upper()}</span>
                                <span style="font-size: 0.7em; color: #8E8E93;">{item.created_at.strftime('%H:%M')}</span>
                            </div>
                            <h5 style="margin: 10px 0; color: white;">{item.title}</h5>
                            <p style="font-size: 0.85em; color: #E5E5E7; line-height: 1.4;">{item.content[:150]}...</p>
                        </div>
                        """, unsafe_allow_html=True)
