import os, requests, json
from dotenv import load_dotenv

load_dotenv(".env")
EP, KEY, REGION = os.environ["AI_ENDPOINT"].rstrip("/"), os.environ["AI_KEY"], os.environ["AI_REGION"]

# ---------- 1. Translator: detect language + translate to English ----------
def translate(texts, to="en"):
    r = requests.post("https://api.cognitive.microsofttranslator.com/translate",
                      params={"api-version": "3.0", "to": to},
                      headers={"Ocp-Apim-Subscription-Key": KEY,
                               "Ocp-Apim-Subscription-Region": REGION,
                               "Content-Type": "application/json"},
                      json=[{"text": t} for t in texts])
    r.raise_for_status()
    return [(x["detectedLanguage"]["language"], x["translations"][0]["text"]) for x in r.json()]

# ---------- 2. Language service: sentiment, key phrases, PII ----------
def language(kind, texts):
    body = {"kind": kind,
            "analysisInput": {"documents": [{"id": str(i), "language": "en", "text": t}
                                            for i, t in enumerate(texts)]}}
    r = requests.post(f"{EP}/language/:analyze-text?api-version=2023-04-01",
                      headers={"Ocp-Apim-Subscription-Key": KEY}, json=body)
    r.raise_for_status()
    return r.json()["results"]["documents"]

feedback = [
    "The new leave portal is fantastic, approvals now take minutes instead of days!",
    "కొత్త ల్యాప్‌టాప్ చాలా నెమ్మదిగా ఉంది, పని చేయడం కష్టంగా ఉంది.",            # Telugu
    "Das Gehaltsportal ist ständig offline. Sehr frustrierend.",                  # German
    "Please call me on 98765 43210 or email ravi.kumar@contoso.com about my claim.",
]

print("=== 1. Detect language + translate ===")
translated = translate(feedback)
for (lang, en) in translated:
    print(f"[{lang}] {en}")
english = [en for _, en in translated]

print("\n=== 2. Sentiment ===")
for d in language("SentimentAnalysis", english):
    s = d["confidenceScores"]
    print(f"{d['sentiment']:<9} pos={s['positive']:.2f} neg={s['negative']:.2f}")

print("\n=== 3. Key phrases ===")
for d in language("KeyPhraseExtraction", english):
    print(d["keyPhrases"])

print("\n=== 4. PII masking (before storing) ===")
for d in language("PiiEntityRecognition", english):
    print(d["redactedText"])
    for e in d["entities"]:
        print(f"   - {e['category']}: {e['text']}")

# ---------- 3. Speech: text to speech in Telugu ----------
reply_en = "Thank you for your feedback. Our IT team will replace your laptop this week."
reply_te = translate([reply_en], to="te")[0][1]
print(f"\n=== 5. Reply in Telugu ===\n{reply_te}")

ssml = f"""<speak version='1.0' xml:lang='te-IN'>
  <voice name='te-IN-ShrutiNeural'>{reply_te}</voice></speak>"""
r = requests.post(f"https://{REGION}.tts.speech.microsoft.com/cognitiveservices/v1",
                  headers={"Ocp-Apim-Subscription-Key": KEY,
                           "Content-Type": "application/ssml+xml",
                           "X-Microsoft-OutputFormat": "audio-16khz-32kbitrate-mono-mp3"},
                  data=ssml.encode("utf-8"))
r.raise_for_status()
open("reply_te.mp3", "wb").write(r.content)
print("Saved reply_te.mp3 - download it and play it!")