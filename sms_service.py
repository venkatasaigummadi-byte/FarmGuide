# =====================================================================
# FAST2SMS GATEWAY INTEGRATION (REAL MOBILE SMS DISPATCH)
# =====================================================================
import requests

FAST2SMS_API_KEY = "gSG2Qw0dZCC8kvdP1daaPDXJj7NlMBJobApokJSacVVslYUgYAcw2rynimMV"

def send_real_mobile_sms(mobile_number, message_text):
    """
    Sends real Unicode text SMS to Indian mobile numbers via Fast2SMS.
    Supports Telugu, Hindi, Tamil, Kannada, Malayalam, Marathi, and English.
    """
    url = "https://www.fast2sms.com/dev/bulkV2"
    
    clean_number = (
        str(mobile_number)
        .strip()
        .replace("+91", "")
        .replace(" ", "")
        .replace("-", "")
    )
    
    headers = {
        "authorization": FAST2SMS_API_KEY.strip(),
        "Content-Type": "application/x-www-form-urlencoded",
        "cache-control": "no-cache"
    }
    
    payload = {
        "authorization": FAST2SMS_API_KEY.strip(),
        "route": "q",
        "message": message_text,
        "language": "unicode",
        "flash": 0,
        "numbers": clean_number
    }

    try:
        response = requests.post(url, data=payload, headers=headers, timeout=12)
        res_data = response.json()
        
        if res_data.get("return") is True:
            return True, "SMS delivered successfully via Fast2SMS Cellular Gateway!"
        else:
            err_msg = res_data.get("message", ["Delivery failed"])
            if isinstance(err_msg, list):
                err_msg = err_msg[0]
            return False, str(err_msg)
            
    except Exception as e:
        return False, f"Gateway connection error: {e}"