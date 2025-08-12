#  (개발용 더미)

import logging
log = logging.getLogger("sms")

async def send_otp_sms(phone: str, code: str):
    # 여기서 실제 문자 발송 서비스 연동
    log.warning(f"[DEV] Send OTP to {phone}: {code}")