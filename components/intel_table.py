import streamlit as st
import pandas as pd
from components.us_map import US_STATES
from services import IntelligenceService

def render_intelligence_table(df: pd.DataFrame):
    """
    Renders an editable Streamlit data_editor table of intelligence items.
    """
    if df.empty:
        st.info("💡 目前沒有符合條件的情報，您可以在表格下方點擊新增按鈕手動輸入，或者前往爬蟲頁面抓取。")
    
    # Configure columns for editing
    edited_df = st.data_editor(
        df,
        num_rows="dynamic",
        column_config={
            "ID": st.column_config.NumberColumn("ID", disabled=True, format="%d"),
            "州別": st.column_config.SelectboxColumn(
                "州別", 
                options=["FEDERAL", "Unknown"] + US_STATES, 
                width="small",
                required=True
            ),
            "類別": st.column_config.SelectboxColumn(
                "類別", 
                options=["市場資訊", "法規資訊", "競品動態"], 
                width="small",
                required=True
            ),
            "標題": st.column_config.TextColumn("標題", width="medium", required=True),
            "內容摘要": st.column_config.TextColumn("內容摘要", width="large"),
            "來源網站": st.column_config.TextColumn("來源網站", width="medium"),
            "來源類型": st.column_config.TextColumn("來源類型", disabled=True),
            "人工修改": st.column_config.CheckboxColumn("人工修改", disabled=True),
            "建立時間": st.column_config.TextColumn("建立時間", disabled=True)
        },
        use_container_width=True,
        key="intel_table_editor"
    )

    # Detect if changes were made
    changes_detected = False
    
    # If number of rows changed or any cell values are different
    if not edited_df.equals(df):
        changes_detected = True

    if changes_detected:
        col1, col2 = st.columns([1, 6])
        with col1:
            if st.button("💾 儲存所有變更", type="primary", use_container_width=True):
                with st.spinner("正在儲存變更..."):
                    success = IntelligenceService.update_records(edited_df, df)
                    if success:
                        st.success("變更已成功儲存！")
                        st.rerun()
                    else:
                        st.error("儲存變更時發生錯誤。")
        with col2:
            st.warning("⚠️ 偵測到未儲存的變更，請點擊「儲存所有變更」按鈕進行存檔。")
