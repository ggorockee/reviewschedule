from datetime import datetime
from zoneinfo import ZoneInfo
from core.config import settings

KST = ZoneInfo(settings.TIMEZONE)

def now_kst() -> datetime:
    return datetime.now(KST)