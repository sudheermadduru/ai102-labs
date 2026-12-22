import time, requests
from azure.identity import DefaultAzureCredential

EP = "https://sudheer-ai102-resource.cognitiveservices.azure.com"
tok = DefaultAzureCredential().get_token("https://cognitiveservices.azure.com/.default").token
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
PDF = ("https://raw.githubusercontent.com/Azure-Samples/cognitive-services-REST-api-samples/"
       "master/curl/form-recognizer/rest-api/invoice.pdf")

r = requests.post(f"{EP}/documentintelligence/documentModels/prebuilt-layout:analyze",
                  params={"api-version": "2024-11-30", "outputContentFormat": "markdown"},
                  headers=H, json={"urlSource": PDF})
r.raise_for_status()
op = r.headers["Operation-Location"]
while (res := requests.get(op, headers=H).json())["status"] not in ("succeeded", "failed"):
    time.sleep(2)

a = res["analyzeResult"]
print(f"Pages: {len(a['pages'])} | Tables: {len(a.get('tables', []))} | "
      f"Paragraphs: {len(a.get('paragraphs', []))}\n")
print("=== Markdown output (first 1200 chars) ===")
print(a["content"][:1200])
