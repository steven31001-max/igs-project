import streamlit as st
from services import IntelligenceService
from components.us_map import US_STATES

STATE_NAMES = {
    "AL": "Alabama 阿拉巴馬州", "AK": "Alaska 阿拉斯加州", "AZ": "Arizona 亞利桑那州", "AR": "Arkansas 阿肯色州",
    "CA": "California 加利福尼亞州", "CO": "Colorado 科羅拉多州", "CT": "Connecticut 康乃狄克州", "DE": "Delaware 德拉瓦州",
    "FL": "Florida 佛羅里達州", "GA": "Georgia 喬治亞州", "HI": "Hawaii 夏威夷州", "ID": "Idaho 愛達荷州",
    "IL": "Illinois 伊利諾州", "IN": "Indiana 印地安納州", "IA": "Iowa 愛荷華州", "KS": "Kansas 堪薩斯州",
    "KY": "Kentucky 肯塔基州", "LA": "Louisiana 路易斯安那州", "ME": "Maine 緬因州", "MD": "Maryland 馬里蘭州",
    "MA": "Massachusetts 麻薩諸塞州", "MI": "Michigan 密西根州", "MN": "Minnesota 明尼蘇達州", "MS": "Mississippi 密西西比州",
    "MO": "Missouri 密蘇里州", "MT": "Montana 蒙大拿州", "NE": "Nebraska 内布拉斯加州", "NV": "Nevada 內華達州",
    "NH": "New Hampshire 新罕布夏州", "NJ": "New Jersey 新澤西州", "NM": "New Mexico 新墨西哥州", "NY": "New York 紐約州",
    "NC": "North Carolina 北卡羅萊納州", "ND": "North Dakota 北達科他州", "OH": "Ohio 俄亥俄州", "OK": "Oklahoma 奧克拉荷馬州",
    "OR": "Oregon 奧勒岡州", "PA": "Pennsylvania 賓夕法尼亞州", "RI": "Rhode Island 羅德島州", "SC": "South Carolina 南卡羅萊納州",
    "SD": "South Dakota 南達科他州", "TN": "Tennessee 田納西州", "TX": "Texas 德克薩斯州", "UT": "Utah 猶他州",
    "VT": "Vermont 佛蒙特州", "VA": "Virginia 維吉尼亞州", "WA": "Washington 華盛頓州", "WV": "West Virginia 西維吉尼亞州",
    "WI": "Wisconsin 威斯康辛州", "WY": "Wyoming 懷俄明州", "DC": "Washington D.C. 華盛頓特區",
    "FEDERAL": "Federal 聯邦層級", "Unknown": "Unknown 未知州別"
}

@st.dialog("州別情報詳情", width="large")
def render_state_dialog(state_code: str):
    """
    Renders details dialog for a selected state.
    """
    state_name = STATE_NAMES.get(state_code, state_code)
    st.subheader(f"📍 {state_name}")
    
    # Get items
    items = IntelligenceService.get_state_details(state_code)
    
    # 1. Summary stats
    market_count = sum(1 for x in items if x.category == "市場資訊")
    legal_count = sum(1 for x in items if x.category == "法規資訊")
    competitor_count = sum(1 for x in items if x.category == "競品動態")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{market_count}</div><div class="stat-label">📈 市場資訊</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{legal_count}</div><div class="stat-label">⚖️ 法規資訊</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{competitor_count}</div><div class="stat-label">🤺 競品動態</div></div>', unsafe_allow_html=True)
        
    st.write("---")

    # Tabs for displaying and adding
    tab_list, tab_add = st.tabs(["📋 現有情報清單", "✍️ 手動新增情報"])

    with tab_list:
        if not items:
            st.info("該州目前尚無情報資料，切換到「手動新增」分頁建立第一筆吧！")
        else:
            for item in items:
                # Determine type tag
                badge_type_class = "badge-crawler" if item.source_type == "crawler" else "badge-manual"
                badge_cat_class = "badge-market" if item.category == "市場資訊" else ("badge-legal" if item.category == "法規資訊" else "badge-competitor")
                
                source_link = f'<a href="{item.source_url}" target="_blank" style="color: #007aff; text-decoration: none;">🔗 來源連結</a>' if item.source_url else ''
                edit_flag = '<span style="font-size: 0.75rem; color: #ff9500; font-weight: 600;">(已人工修改)</span>' if item.is_manually_edited else ''
                
                with st.expander(f"📌 {item.title} {edit_flag}"):
                    st.markdown(f"""
                    <div style="margin-bottom: 12px; display: flex; align-items: center; justify-content: space-between;">
                        <div>
                            <span class="badge {badge_cat_class}">{item.category}</span>
                            <span class="badge {badge_type_class}">{item.source_type.upper()}</span>
                        </div>
                        <div style="font-size: 0.8rem; color: #8e8e93;">
                            {item.created_at.strftime("%Y-%m-%d %H:%M")} {source_link}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.write(item.content)
                    
                    # Direct inline editing inside expander
                    new_title = st.text_input("編輯標題", value=item.title, key=f"title_{item.id}")
                    new_content = st.text_area("編輯內容", value=item.content, height=120, key=f"content_{item.id}")
                    new_cat = st.selectbox("變更類別", ["市場資訊", "法規資訊", "競品動態"], index=["市場資訊", "法規資訊", "競品動態"].index(item.category), key=f"cat_{item.id}")
                    
                    if st.button("💾 儲存修改", key=f"btn_edit_{item.id}"):
                        # Perform inline update via database session mapping
                        from database import SessionLocal, Intelligence
                        db = SessionLocal()
                        try:
                            db_item = db.query(Intelligence).filter(Intelligence.id == item.id).first()
                            if db_item:
                                db_item.title = new_title
                                db_item.content = new_content
                                db_item.category = new_cat
                                db_item.is_manually_edited = True
                                db.commit()
                                st.success("修改成功！")
                                st.rerun()
                        finally:
                            db.close()

    with tab_add:
        st.write("手動輸入情資將會自動歸檔在此州別")
        add_cat = st.selectbox("情報類別", ["市場資訊", "法規資訊", "競品動態"], key="add_dialog_cat")
        add_title = st.text_input("情報標題", placeholder="請輸入簡潔的標題", key="add_dialog_title")
        add_url = st.text_input("來源網站 (選填)", placeholder="https://...", key="add_dialog_url")
        add_content = st.text_area("詳細內容", placeholder="請貼上或輸入情報細節...", key="add_dialog_content")
        
        if st.button("📥 安全存入", use_container_width=True, key="add_dialog_btn"):
            if not add_title or not add_content:
                st.error("標題與內容皆為必填欄位！")
            else:
                success = IntelligenceService.add_single_record(
                    state=state_code,
                    category=add_cat,
                    title=add_title,
                    content=add_content,
                    url=add_url
                )
                if success:
                    st.success("情報已成功新增！")
                    st.rerun()
                else:
                    st.error("儲存失敗，請重試。")
