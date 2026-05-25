import streamlit as st
from services import CrawlerService
from components.us_map import US_STATES

st.markdown('<h1 class="gradient-header" style="font-size: 2.8rem; margin-bottom: 5px;">🕷️ AI 爬蟲管理系統</h1>', unsafe_allow_html=True)
st.markdown('<p style="color: #8e8e93; font-size: 1.1rem; margin-bottom: 25px;">新增、配置與排程 AI 自動情報網頁抓取任務</p>', unsafe_allow_html=True)

# Tabs: List targets / Add new target
tab_list, tab_add = st.tabs(["📋 爬蟲任務清單", "➕ 新增爬蟲任務"])

with tab_add:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("🛠️ 配置新抓取目標")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        # Support pasting multiple URLs
        url_input = st.text_area(
            "目標網頁 URL (若要批次新增，請每行輸入一個網址)", 
            placeholder="https://example.com/news\nhttps://competitor.com/game-lobby",
            height=120
        )
        
        default_prompt = (
            "分析此網頁中所有與博弈、老虎機(Slot)、魚機(AWP)或遊戲平台相關的最新情報。\n"
            "提取出任何市場發展、新產品發布、法規變更或競爭品牌動態。\n"
            "並判斷該情報適用於哪個美國州別代碼（例如 WI、NY、NV 或 FEDERAL），以及分類（市場資訊、法規資訊、競品動態）。"
        )
        prompt_input = st.text_area(
            "AI 擷取與分析指令 (Prompt)", 
            value=default_prompt,
            height=150
        )

    with col_right:
        st.write("🕒 排程設定")
        freq = st.selectbox("執行頻率", ["單次", "每日", "每月", "每年"], index=0)
        
        c_year = st.selectbox("年", [2026, 2027, 2028], index=0)
        
        # Conditional schedule selectors
        c_month = None
        c_day = None
        if freq in ["每月", "每日"]:
            c_month = st.selectbox("月", [i for i in range(1, 13)], index=0)
        if freq in ["每日"]:
            c_day = st.selectbox("日", [i for i in range(1, 32)], index=0)
            
        st.info("💡 批次新增時，所有輸入的網址都將套用相同的 AI 指令與排程設定。")

    if st.button("🚀 新增至爬蟲清單", type="primary", use_container_width=True):
        if not url_input.strip():
            st.error("請輸入至少一個 URL！")
        else:
            urls = [u.strip() for u in url_input.split("\n") if u.strip()]
            success_count = 0
            for url in urls:
                success = CrawlerService.add_target(
                    url=url,
                    prompt=prompt_input,
                    frequency=freq,
                    year=c_year,
                    month=c_month,
                    day=c_day
                )
                if success:
                    success_count += 1
            
            if success_count > 0:
                st.success(f"成功新增 {success_count} 個爬蟲任務！")
                st.rerun()
            else:
                st.error("新增失敗，請檢查網址是否重複。")
    st.markdown('</div>', unsafe_allow_html=True)

with tab_list:
    targets = CrawlerService.get_all_targets()
    
    if not targets:
        st.info("👋 目前沒有任何爬蟲任務。切換到「新增爬蟲任務」建立您的第一個抓取目標吧！")
    else:
        # Bulk run actions
        col_actions, _ = st.columns([1.5, 6])
        with col_actions:
            if st.button("🚀 執行所有爬蟲任務", use_container_width=True, type="primary"):
                progress_text = "正在進行批次爬取與 AI 分析..."
                progress_bar = st.progress(0, text=progress_text)
                
                total = len(targets)
                success_runs = 0
                for i, target in enumerate(targets):
                    progress_bar.progress((i + 1) / total, text=f"{progress_text} ({i+1}/{total}): {target.url[:40]}...")
                    res = CrawlerService.execute_target(target.id)
                    if res["status"] == "success":
                        success_runs += 1
                
                progress_bar.empty()
                st.success(f"全部執行完畢！成功完成 {success_runs}/{total} 個任務。")
                st.rerun()
        
        st.write("---")
        
        # Display targets as cards
        for target in targets:
            badge_freq_style = "badge-market" if target.schedule_frequency == "單次" else "badge-crawler"
            last_run = target.last_run_at.strftime("%Y-%m-%d %H:%M") if target.last_run_at else "從未執行"
            
            with st.container():
                st.markdown(f"""
                <div class="glass-card" style="padding: 20px; margin-bottom: 15px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                        <span style="font-weight: 600; font-size: 1.1rem; color: #ffffff; word-break: break-all;">🔗 {target.url}</span>
                        <div>
                            <span class="badge {badge_freq_style}">{target.schedule_frequency}</span>
                            <span class="badge badge-manual">年: {target.schedule_year}</span>
                        </div>
                    </div>
                    <div style="font-size: 0.85rem; color: #8e8e93; margin-bottom: 10px;">
                        🕒 上次執行時間：{last_run}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Expandable parameters & operations
                col_left_op, col_right_op = st.columns([6, 2])
                with col_left_op:
                    with st.expander("🔍 檢視 AI 指令"):
                        st.text(target.prompt)
                
                with col_right_op:
                    op_col1, op_col2 = st.columns(2)
                    with op_col1:
                        if st.button("▶️ 執行", key=f"run_{target.id}", use_container_width=True):
                            with st.spinner("AI 抓取分析中..."):
                                res = CrawlerService.execute_target(target.id)
                                if res["status"] == "success":
                                    st.success(f"執行成功！狀態: {res['db_status']}")
                                    st.rerun()
                                else:
                                    st.error(f"執行失敗: {res['message']}")
                    with op_col2:
                        if st.button("🗑️ 刪除", key=f"del_{target.id}", use_container_width=True):
                            if CrawlerService.delete_target(target.id):
                                st.success("已刪除！")
                                st.rerun()
                            else:
                                st.error("刪除失敗")
            st.markdown("<br>", unsafe_allow_html=True)
