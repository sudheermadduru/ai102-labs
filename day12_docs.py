import os, time, requests
from dotenv import load_dotenv

load_dotenv(".env")
EP, KEY = os.environ["AI_ENDPOINT"].rstrip("/"), os.environ["AI_KEY"]
H = {"Ocp-Apim-Subscription-Key": KEY, "Content-Type": "application/json"}

# Microsoft's public sample files
INVOICE_URL = ("https://raw.githubusercontent.com/Azure-Samples/cognitive-services-REST-api-samples/"
               "master/curl/form-recognizer/rest-api/invoice.pdf")
IMAGE_URL = ("https://learn.microsoft.com/azure/ai-services/computer-vision/media/"
             "quickstarts/presentation.png")

# ---------- 1. Azure AI Vision: caption + tags + OCR ----------
print("=== 1. Image Analysis ===")
r = requests.post(f"{EP}/computervision/imageanalysis:analyze",
                  params={"api-version": "2024-02-01", "features": "caption,tags,read"},
                  headers=H, json={"url": IMAGE_URL})
r.raise_for_status()
v = r.json()
print("Caption :", v["captionResult"]["text"], f"({v['captionResult']['confidence']:.2f})")
print("Tags    :", [t["name"] for t in v["tagsResult"]["values"][:6]])
lines = [l["text"] for b in v["readResult"]["blocks"] for l in b["lines"]]
print("OCR text:", lines[:5])

# ---------- 2. Document Intelligence: prebuilt invoice ----------
print("\n=== 2. Invoice extraction ===")
r = requests.post(f"{EP}/documentintelligence/documentModels/prebuilt-invoice:analyze",
                  params={"api-version": "2024-11-30"}, headers=H, json={"urlSource": INVOICE_URL})
r.raise_for_status()
op_url = r.headers["Operation-Location"]          # long-running operation: poll for result
while True:
    res = requests.get(op_url, headers=H).json()
    if res["status"] in ("succeeded", "failed"):
        break
    time.sleep(2)
doc = res["analyzeResult"]["documents"][0]["fields"]

def val(f):
    if not f: return None, 0
    c = f.get("confidence", 0)
    for k in ("valueString", "valueDate", "valueNumber"):
        if k in f: return f[k], c
    if "valueCurrency" in f: return f["valueCurrency"]["amount"], c
    return f.get("content"), c

LOW_CONF = 0.80
review = []
for name in ["VendorName", "CustomerName", "InvoiceId", "InvoiceDate", "InvoiceTotal"]:
    value, conf = val(doc.get(name))
    flag = "  <-- REVIEW" if conf < LOW_CONF else ""
    if flag: review.append(name)
    print(f"{name:<13}: {value}  (confidence {conf:.2f}){flag}")

print("\nLine items:")
items = doc.get("Items", {}).get("valueArray", [])
for it in items:
    f = it["valueObject"]
    desc, _ = val(f.get("Description"))
    amt, _ = val(f.get("Amount"))
    print(f"  - {desc}: {amt}")

# ---------- 3. Business rules in CODE (Day 9 lesson) ----------
print("\n=== 3. Expense policy check ===")
BANNED = ["alcohol", "beer", "wine", "whisky", "liquor"]
total, _ = val(doc.get("InvoiceTotal"))
issues = [f"Line '{val(i['valueObject'].get('Description'))[0]}' looks like alcohol (POL-EX-003)"
          for i in items
          if any(b in str(val(i["valueObject"].get("Description"))[0]).lower() for b in BANNED)]
if total and total > 500:
    issues.append(f"Total {total} is above the Rs 500 auto-approval limit")
if review:
    issues.append(f"Low-confidence fields need a human check: {review}")

print("Decision:", "SEND TO HUMAN REVIEW" if issues else "AUTO-APPROVE")
for i in issues:
    print("  -", i)