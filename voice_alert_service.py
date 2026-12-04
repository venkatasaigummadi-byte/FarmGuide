import os
from gtts import gTTS
from twilio.rest import Client

# =====================================================================
# 1. CONFIGURATION & CREDENTIALS
# =====================================================================
# Twilio credentials (leave empty or use test credentials if running locally)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "YOUR_TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN  = os.getenv("TWILIO_AUTH_TOKEN", "YOUR_TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUM   = os.getenv("TWILIO_PHONE_NUM", "+1234567890")

# Supported language codes for gTTS
SUPPORTED_VOICE_LANGS = {
    "te": "te",   # Telugu
    "hi": "hi",   # Hindi
    "ta": "ta",   # Tamil
    "ml": "ml",   # Malayalam
    "kn": "kn",   # Kannada
    "mr": "mr",   # Marathi
    "en": "en"    # English
}

# =====================================================================
# 2. LOCALIZED ALERT MESSAGE TEMPLATES
# =====================================================================
VOICE_ALERT_TEMPLATES = {
    "drought_warning": {
        "te": "హెచ్చరిక: మీ పొలంలో నేల తేమ చాలా తక్కువగా ఉంది. ఉష్ణోగ్రత ఎక్కువగా ఉంది. పంట నష్టం జరగకుండా వెంటనే నీరు పెట్టండి.",
        "hi": "चेतावनी: आपके खेत में मिट्टी की नमी बहुत कम है और तापमान अधिक है। फसल को नुकसान से बचाने के लिए तुरंत सिंचाई करें।",
        "ta": "எச்சரிக்கை: உங்கள் நிலத்தில் மண்ணின் ஈரப்பதம் மிகவும் குறைவாக உள்ளது. பயிர் சேதத்தை தவிர்க்க உடனடியாக நீர் பாய்ச்சவும்.",
        "ml": "മുന്നറിയിപ്പ്: നിങ്ങളുടെ കൃഷിയിടത്തിൽ ഈർപ്പം വളരെ കുറവാണ്. വിള നാശം ഒഴിവാക്കാൻ ഉടൻ നനയ്ക്കുക.",
        "kn": "ಎಚ್ಚರಿಕೆ: ನಿಮ್ಮ ಜಮೀನಿನಲ್ಲಿ ಮಣ್ಣಿನ ತೇವಾಂಶ ಕಡಿಮೆಯಾಗಿದೆ. ಬೆಳೆ ರಕ್ಷಿಸಲು ತಕ್ಷಣ ನೀರು ಹಾಯಿಸಿ.",
        "mr": "सूचना: तुमच्या शेतातील जमिनीचा ओलावा खूप कमी झाला आहे. पिकाचे नुकसान टाळण्यासाठी त्वरित पाणी द्या.",
        "en": "Warning: Critical soil moisture depletion detected on your farm. High thermal stress. Please irrigate immediately."
    },
    "waterlog_warning": {
        "te": "గమనిక: మీ పొలంలో భారీ వర్షం పడుతోంది. మోటారు పంపింగ్ ఆపివేసి నీరు బయటకు పోయేలా చూడండి.",
        "hi": "सूचना: खेत में भारी बारिश हो रही है। कृपया सिंचाई मोटर बंद करें और जल निकासी सुनिश्चित करें।",
        "ta": "தகவல்: நிலத்தில் அதிக மழை பெய்கிறது. மோட்டாரை அணைத்து வடிகால் பாதையை சரிசெய்யவும்.",
        "ml": "അറിയിപ്പ്: കനത്ത മഴ രേഖപ്പെടുത്തി. മോട്ടോർ ഓഫ് ചെയ്യുക, വെള്ളക്കെട്ട് ഒഴിവാക്കുക.",
        "kn": "ಸೂಚನೆ: ಜಮೀನಿನಲ್ಲಿ ಭಾರಿ ಮಳೆ ಬರುತ್ತಿದೆ. ಮೋಟರ್ ಆಫ್ ಮಾಡಿ ನೀರು ಹರಿದುಹೋಗಲು ದಾರಿ ಮಾಡಿ.",
        "mr": "सूचना: शेतात मुसळधार पाऊस सुरू आहे. मोटार बंद करा आणि पाण्याचा निचरा करा.",
        "en": "Notice: Heavy rainfall detected. Turn off irrigation motors and clear water drainage paths."
    }
}

# =====================================================================
# 3. TEXT-TO-SPEECH SYNTHESIZER
# =====================================================================
def generate_voice_file(text: str, lang_code: str = "te", output_filename: str = "farm_voice_alert.mp3") -> str:
    """
    Converts alert text into an MP3 audio file in the target language.
    """
    try:
        # Fallback to English if the specific dialect is not supported by gTTS
        target_lang = SUPPORTED_VOICE_LANGS.get(lang_code, "en")
        tts = gTTS(text=text, lang=target_lang, slow=False)
        tts.save(output_filename)
        return output_filename
    except Exception as e:
        print(f"Error generating voice file: {e}")
        return ""

# =====================================================================
# 4. OUTBOUND TELEPHONY DISPATCHER (TWILIO IVR)
# =====================================================================
def dispatch_automated_call(to_phone: str, message_text: str, lang_code: str = "te", audio_public_url: str = None) -> bool:
    """
    Initiates an outbound call to the farmer's phone number.
    Plays a hosted audio URL or uses native Twilio text-to-speech.
    """
    if not TWILIO_ACCOUNT_SID or TWILIO_ACCOUNT_SID == "YOUR_TWILIO_ACCOUNT_SID":
        print(f"[Simulated Call] Outbound call to {to_phone} with message: {message_text}")
        return True

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # If a public MP3 link is available, use <Play>, otherwise use <Say>
        if audio_public_url:
            twiml_content = f"<Response><Play>{audio_public_url}</Play></Response>"
        else:
            twiml_content = f"<Response><Say language='en-IN'>{message_text}</Say></Response>"

        call = client.calls.create(
            twiml=twiml_content,
            to=to_phone,
            from_=TWILIO_PHONE_NUM
        )
        print(f"Call placed successfully. SID: {call.sid}")
        return True
    except Exception as e:
        print(f"Failed to place automated voice call: {e}")
        return False