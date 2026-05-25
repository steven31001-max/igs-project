import pandas as pd
from datetime import datetime
from database import SessionLocal, Intelligence, CrawlerTarget, upsert_scraped_intelligence
from intelligence_pipeline import fetch_markdown_from_url, analyze_with_gemini

class IntelligenceService:
    @staticmethod
    def get_filtered_df(state=None, category=None, keyword=None, source_type=None) -> pd.DataFrame:
        db = SessionLocal()
        try:
            query = db.query(Intelligence)
            if state and state != "全部":
                query = query.filter(Intelligence.state == state)
            if category and category != "全部":
                query = query.filter(Intelligence.category == category)
            if source_type and source_type != "全部":
                query = query.filter(Intelligence.source_type == source_type.lower())
            if keyword:
                search_filter = f"%{keyword}%"
                query = query.filter(
                    (Intelligence.title.like(search_filter)) | 
                    (Intelligence.content.like(search_filter))
                )
            
            records = query.order_by(Intelligence.created_at.desc()).all()
            
            data = []
            for r in records:
                data.append({
                    "ID": r.id,
                    "州別": r.state,
                    "標題": r.title,
                    "類別": r.category,
                    "內容摘要": r.content if r.content else "",
                    "來源網站": r.source_url if r.source_url else "",
                    "來源類型": r.source_type,
                    "人工修改": r.is_manually_edited,
                    "建立時間": r.created_at.strftime("%Y-%m-%d %H:%M:%S")
                })
            
            return pd.DataFrame(data) if data else pd.DataFrame(columns=[
                "ID", "州別", "標題", "類別", "內容摘要", "來源網站", "來源類型", "人工修改", "建立時間"
            ])
        finally:
            db.close()

    @staticmethod
    def update_records(edited_df: pd.DataFrame, original_df: pd.DataFrame):
        """Processes data_editor modifications: updates, additions, and deletions."""
        db = SessionLocal()
        try:
            # 1. Handle Deletions
            original_ids = set(original_df["ID"]) if not original_df.empty else set()
            edited_ids = set(edited_df["ID"]) if not edited_df.empty else set()
            deleted_ids = original_ids - edited_ids
            
            for d_id in deleted_ids:
                item = db.query(Intelligence).filter(Intelligence.id == d_id).first()
                if item:
                    db.delete(item)
            
            # 2. Handle Updates & Additions
            for _, row in edited_df.iterrows():
                row_id = row.get("ID")
                # Add check if it's a new row (e.g. pd.isna(row_id) or None)
                if pd.isna(row_id) or row_id is None or row_id == "":
                    # New manual addition
                    new_item = Intelligence(
                        state=row.get("州別", "FEDERAL"),
                        title=row.get("標題", "未命名情報"),
                        category=row.get("類別", "市場資訊"),
                        content=row.get("內容摘要", ""),
                        source_url=row.get("來源網站", None) if row.get("來源網站") else None,
                        source_type="manual",
                        is_manually_edited=True
                    )
                    db.add(new_item)
                else:
                    # Existing record update
                    item = db.query(Intelligence).filter(Intelligence.id == int(row_id)).first()
                    if item:
                        # Detect if values changed
                        has_changed = (
                            item.state != row.get("州別") or
                            item.title != row.get("標題") or
                            item.category != row.get("類別") or
                            item.content != row.get("內容摘要") or
                            item.source_url != (row.get("來源網站") if row.get("來源網站") else None)
                        )
                        if has_changed:
                            item.state = row.get("州別")
                            item.title = row.get("標題")
                            item.category = row.get("類別")
                            item.content = row.get("內容摘要")
                            item.source_url = row.get("來源網站") if row.get("來源網站") else None
                            item.is_manually_edited = True
                            item.updated_at = datetime.utcnow()
            
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            print(f"Error updating database: {e}")
            return False
        finally:
            db.close()

    @staticmethod
    def get_state_summary() -> dict:
        """Returns intelligence count and categories for each state."""
        db = SessionLocal()
        try:
            items = db.query(Intelligence).all()
            summary = {}
            for item in items:
                st = item.state if item.state else "FEDERAL"
                if st not in summary:
                    summary[st] = {
                        "count": 0,
                        "市場資訊": 0,
                        "法規資訊": 0,
                        "競品動態": 0
                    }
                summary[st]["count"] += 1
                if item.category in summary[st]:
                    summary[st][item.category] += 1
            return summary
        finally:
            db.close()

    @staticmethod
    def get_state_details(state: str) -> list:
        db = SessionLocal()
        try:
            return db.query(Intelligence).filter(Intelligence.state == state).order_by(Intelligence.created_at.desc()).all()
        finally:
            db.close()

    @staticmethod
    def add_single_record(state, category, title, content, url=None) -> bool:
        db = SessionLocal()
        try:
            item = Intelligence(
                state=state,
                category=category,
                title=title,
                content=content,
                source_url=url if url else None,
                source_type="manual",
                is_manually_edited=True
            )
            db.add(item)
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False
        finally:
            db.close()


class CrawlerService:
    @staticmethod
    def get_all_targets():
        db = SessionLocal()
        try:
            return db.query(CrawlerTarget).all()
        finally:
            db.close()

    @staticmethod
    def add_target(url, prompt, frequency, year, month=None, day=None) -> bool:
        db = SessionLocal()
        try:
            # Check if url already exists
            existing = db.query(CrawlerTarget).filter(CrawlerTarget.url == url).first()
            if existing:
                existing.prompt = prompt
                existing.schedule_frequency = frequency
                existing.schedule_year = year
                existing.schedule_month = month
                existing.schedule_day = day
                existing.is_active = True
            else:
                target = CrawlerTarget(
                    url=url,
                    prompt=prompt,
                    schedule_frequency=frequency,
                    schedule_year=year,
                    schedule_month=month,
                    schedule_day=day
                )
                db.add(target)
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False
        finally:
            db.close()

    @staticmethod
    def delete_target(target_id: int) -> bool:
        db = SessionLocal()
        try:
            target = db.query(CrawlerTarget).filter(CrawlerTarget.id == target_id).first()
            if target:
                db.delete(target)
                db.commit()
                return True
            return False
        except Exception:
            db.rollback()
            return False
        finally:
            db.close()

    @staticmethod
    def execute_target(target_id: int) -> dict:
        """Executes a single crawler target, fetches content, analyzes using AI, and saves."""
        db = SessionLocal()
        try:
            target = db.query(CrawlerTarget).filter(CrawlerTarget.id == target_id).first()
            if not target:
                return {"status": "error", "message": "找不到該爬蟲目標"}

            url = target.url
            prompt = target.prompt

            # 1. Fetch content
            html_text = fetch_markdown_from_url(url)
            if html_text.startswith("Error fetching URL:"):
                return {"status": "error", "message": html_text}

            # 2. Analyze with Gemini
            result = analyze_with_gemini(html_text, prompt)
            if "error" in result:
                return {"status": "error", "message": result["error"]}

            # 3. Upsert into database
            status = upsert_scraped_intelligence(
                state=result.get("state", "FEDERAL"),
                category=result.get("category", "市場資訊"),
                title=result.get("title", "未命名情報"),
                content=result.get("content", ""),
                source_url=url
            )

            # Update last run time
            target.last_run_at = datetime.utcnow()
            db.commit()

            return {
                "status": "success", 
                "db_status": status,
                "data": result
            }
        except Exception as e:
            db.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            db.close()
