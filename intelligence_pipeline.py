import os
import json
import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GENAI_API_KEY = os.getenv("GOOGLE_API_KEY")
if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

def fetch_markdown_from_url(url):
    """
    從 URL 獲取網頁內容並轉為簡單的文本/Markdown 格式。
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 移除不必要的標籤
        for script_or_style in soup(["script", "style", "nav", "footer", "header"]):
            script_or_style.decompose()
            
        # 取得乾淨文本
        text = soup.get_text(separator='\n')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return '\n'.join(lines)
    except Exception as e:
        return f"Error fetching URL: {str(e)}"

def analyze_with_gemini(markdown_text, user_prompt):
    """
    呼叫 Gemini 1.5 Flash 分析文本並回傳結構化 JSON。
    """
    if not GENAI_API_KEY:
        return {"error": "Google API Key not configured in .env"}

    model = genai.GenerativeModel('gemini-1.5-flash')
    
    system_prompt = """
    你是一位專業的博弈產業情報分析師。
    請分析下方的網頁內容，並根據使用者的需求 (User Prompt) 提煉情報。
    你必須嚴格遵守以下輸出格式，僅輸出一個 JSON 物件，不要有任何 Markdown 代碼塊或額外文字。
    
    JSON 格式需求：
    {
        "title": "情報標題 (簡潔有力)",
        "content": "情報詳細內容 (根據 User Prompt 提煉)",
        "category": "必須從 [市場資訊, 法規資訊, 競品動態] 中選一個",
        "state": "必須判定州別代碼 [WI, NY, NV, FEDERAL] 之一。若無法判斷則預設 FEDERAL"
    }
    """
    
    full_prompt = f"{system_prompt}\n\nUser Prompt: {user_prompt}\n\nWeb Content:\n{markdown_text[:8000]}"
    
    try:
        response = model.generate_content(full_prompt)
        # 清除可能存在的 Markdown 包裝 (如 ```json ... ```)
        raw_text = response.text.strip().replace('```json', '').replace('```', '')
        return json.loads(raw_text)
    except Exception as e:
        return {"error": f"Gemini Analysis Failed: {str(e)}"}
