# newsbot/config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Files
NEWS_FILE = os.path.join(BASE_DIR, "news.json")
OLD_NEWS_FILE = os.path.join(BASE_DIR, "old_news.json")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# ForexFactory
FOREXFACTORY_BASE = "https://www.forexfactory.com"
FOREXFACTORY_NEWS_URL = f"{FOREXFACTORY_BASE}/news"

# DeepSeek (hardcoded as requested)
DEEPSEEK_API_KEY = "sk-2073e40be19b4848a6c94310d8259069"
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-reasoner"
DEEPSEEK_URL = f"{DEEPSEEK_BASE_URL}/v1/chat/completions"

# Telegram config (hardcoded)
TELEGRAM_TOKEN = "8390881697:AAGk81gPyxRKOJInhLMRPjTT45ygK1YPpqA"
UNBIASED_GROUP_ID = -1003082308215
BIASED_GROUP_ID = -1002519061327

# Asset topics mapping
ASSET_TOPICS = {
    "A50": 93,
    "HANGSENG": 86,
    "DOW_NAS": 88,
    "FTSE": 94,
    "SWISS20": 101,
    "IBEX35": 100,
    "CAC40": 99,
    "AEX25": 98,
    "DAX30": 95,
    "NIKKEI225": 96,
    "EUROSTOXX50": 97,
    "ASX":108,
    "DXY": 500,
    
}

# Target assets
TARGET_ASSETS = [
    "A50", "HANGSENG", "DOW_NAS", "FTSE", "SWISS20", "IBEX35", "CAC40", "AEX25","DAX30", "NIKKEI225", "EUROSTOXX50", "ASX", "DXY"
]
