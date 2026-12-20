import os, json, urllib.request
from dotenv import load_dotenv
load_dotenv(".env")
key = os.environ["GEMINI_API_KEY"]
base = "https://generativelanguage.googleapis.com/v1beta"

def call(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

models = call(f"{base}/models?key={key}")["models"]
ok = [m["name"] for m in models if "generateContent" in m.get("supportedGenerationMethods", [])]
print("MODELS:", *ok[:15], sep="\n  ")
flash = [n for n in ok if "flash" in n]
if flash:
    name = flash[0]
    print("TRYING:", name)
    body = json.dumps({"contents": [{"parts": [{"text": "Explain how AI works in a few words"}]}]}).encode()
    r = call(f"{base}/{name}:generateContent?key={key}", body)
    print(r["candidates"][0]["content"]["parts"][0]["text"])
