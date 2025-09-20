import google.generativeai as genai

# 🔐 Your Gemini API key
GEMINI_API_KEY = 'AIzaSyDQbdtSWqvWgR0lwINInRGeo_0BQT8DEZM'

# ✅ Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

def analyze_url_context(url):
    prompt = f"""
    Given the URL "{url}", determine whether it is a legitimate domain or possibly a phishing attempt.
    Look for signs like fake brand names, suspicious keywords (login, verify, update), or misleading structure.
    Reply only with one word: Legitimate or Phishing.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("Gemini API error:", e)
        return None
