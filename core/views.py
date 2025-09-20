
import joblib
import numpy as np
import re
from urllib.parse import urlparse
from django.shortcuts import render
import os
import requests


# ✅ Google Custom Search API Configuration
GOOGLE_API_KEY = 'AIzaSyDQbdtSWqvWgR0lwINInRGeo_0BQT8DEZM'
SEARCH_ENGINE_ID = '00e77d941442c4cc1'

# ✅ Load the trained model
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(BASE_DIR, 'model', 'best_model.pkl')
model = joblib.load(model_path)

# ✅ Feature extraction logic (must match training features)
def extract_features(url):
    parsed = urlparse(url)
    features = [
        len(url),
        len(parsed.netloc),
        url.count('.'),
        url.count('@'),
        url.count('-'),
        url.count('='),
        1 if url.startswith("https") else 0,
        1 if "//" in url else 0,
        1 if re.search(r"\d", url) else 0,
        1 if re.search(r"\d", parsed.netloc) else 0,
        1 if re.search(r'%[0-9a-fA-F]{2}', url) else 0,
        1 if len(parsed.path) > 20 else 0,
        1 if "login" in url.lower() else 0,
        1 if "bank" in url.lower() else 0,
        1 if "secure" in url.lower() else 0,
        1 if "update" in url.lower() else 0,
        1 if url.count('.') > 3 else 0,
    ]
    while len(features) < 30:
        features.append(0)
    return np.array(features[:30])

# ✅ Expand shortened URLs
def expand_url(short_url):
    try:
        response = requests.head(short_url, allow_redirects=True, timeout=5)
        return response.url
    except:
        return short_url

# ✅ Check domain reputation using Google Custom Search
def check_with_google_custom_search(domain):
    try:
        query = f"site:{domain}"
        url = f"https://www.googleapis.com/customsearch/v1?q={query}&key={GOOGLE_API_KEY}&cx={SEARCH_ENGINE_ID}"
        response = requests.get(url)
        data = response.json()

        if 'items' in data:
            return 'Legitimate'
        else:
            return 'Unknown'
    except Exception as e:
        print("Google Custom Search error:", e)
        return 'Unknown'

# ✅ Home Page View
def home(request):
    return render(request, 'home.html')

# ✅ URL Check View with expanded URL, Google & ML fallback
def check(request):
    result = None
    url_input = None
    if request.method == 'POST':
        url_input = request.POST.get('url')
        expanded_url = expand_url(url_input)
        domain = urlparse(expanded_url).netloc.lower().replace("www.", "")

        # 🔎 Known URL shorteners
        shorteners = ['bit.ly', 'is.gd', 't.co', 'tinyurl.com', 'goo.gl']
        if domain in shorteners:
            result = "⚠️ Shortened URL — caution advised"
        else:
            # 🔎 Google check
            google_verdict = check_with_google_custom_search(domain)
            if google_verdict == 'Legitimate':
                result = "Legitimate (via Google)"
            else:
                # 🤖 Fallback to ML
                features = extract_features(expanded_url)
                prediction = model.predict([features])[0]
                prob = model.predict_proba([features])[0][1]
                result = f"Phishing ({prob * 100:.2f}%)" if prediction == 1 else f"Legitimate ({(1 - prob) * 100:.2f}%)"

    return render(request, 'check.html', {'result': result, 'url_input': url_input})

# ✅ About Page View
def about(request):
    return render(request, 'about.html')
