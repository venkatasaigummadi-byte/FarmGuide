# =====================================================================
# FAST2SMS GATEWAY INTEGRATION (REAL MOBILE SMS DISPATCH)
# =====================================================================
import requests

# Paste your actual copied API key between the quotes:
FAST2SMS_API_KEY = "Lw2njfliDk9UNe7CcyzBSMH4rsg3bWA5Gu6YEdJxpaVoZtXPvTN3IATwUe697ClmoXiyxdHBPWJQzGEf"

def send_real_mobile_sms(mobile_number, message_text):
    """
    Sends a real SMS alert directly to an Indian mobile number
    using the Fast2SMS Quick SMS Unicode route.
    """
    url = "https://www.fast2sms.com/dev/bulkV2"

    # Strip any country codes, spaces, or hyphens to keep exactly 10 digits
    clean_number = (
        str(mobile_number)
        .strip()
        .replace("+91", "")
        .replace(" ", "")
        .replace("-", "")
    )

    # Payload configured for Unicode (Telugu/Hindi) and Quick SMS route ('q')
    payload = {
        "authorization": FAST2SMS_API_KEY,
        "message": message_text,
        "language": "unicode",
        "route": "q",
        "numbers": clean_number
    }

    headers = {
        "cache-control": "no-cache"
    }

    try:
        response = requests.post(url, data=payload, headers=headers, timeout=10)
        res_data = response.json()

        # Fast2SMS returns {"return": True, ...} on successful queue
        if res_data.get("return") is True:
            return True, "SMS delivered successfully!"
        else:
            err_msg = res_data.get("message", ["Delivery failed"])
            if isinstance(err_msg, list):
                err_msg = err_msg[0]
            return False, str(err_msg)

    except Exception as e:
        return False, f"Network/Connection Error: {e}"