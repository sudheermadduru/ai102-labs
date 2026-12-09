import os, time
from dotenv import load_dotenv
from openai import OpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SimpleField, SearchableField, SearchField, SearchFieldDataType,
    VectorSearch, HnswAlgorithmConfiguration, VectorSearchProfile)
from azure.search.documents.models import VectorizedQuery

load_dotenv()
aoai = OpenAI(base_url=os.environ["AOAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
              api_key=os.environ["AOAI_KEY"])
EMB = os.environ["AOAI_EMBED"]
cred = AzureKeyCredential(os.environ["SEARCH_KEY"])
ENDPOINT = os.environ["SEARCH_ENDPOINT"]
INDEX = "hr-policies"

docs = [
    ("Remote work policy", "POL-RW-001. Employees may work from home up to two days per week with manager approval."),
    ("Leave policy", "POL-LV-002. Staff get 24 days of paid annual leave. Sick leave needs a doctor's note after 3 days."),
    ("Expense policy", "POL-EX-003. Travel and meal costs are reimbursed within 30 days with receipts. Alcohol is not reimbursed."),
    ("IT security policy", "POL-IT-004. Passwords must be changed every 90 days. MFA is mandatory for all accounts."),
    ("Laptop policy", "POL-LT-005. Lost or stolen laptops must be reported to the service desk within 24 hours."),
    ("Training policy", "POL-TR-006. Each employee has a yearly budget of Rs 50,000 for certifications such as Azure exams."),
]

def embed(texts):
    return [d.embedding for d in aoai.embeddings.create(model=EMB, input=texts).data]

# 1. Create the index (like defining SharePoint list columns)
vecs = embed([c for _, c in docs])
DIM = len(vecs[0])
fields = [
    SimpleField(name="id", type=SearchFieldDataType.String, key=True),
    SearchableField(name="title", type=SearchFieldDataType.String),
    SearchableField(name="content", type=SearchFieldDataType.String),
    SearchField(name="contentVector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True, vector_search_dimensions=DIM, vector_search_profile_name="vprofile"),
]
vs = VectorSearch(algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
                  profiles=[VectorSearchProfile(name="vprofile", algorithm_configuration_name="hnsw")])
SearchIndexClient(ENDPOINT, cred).create_or_update_index(SearchIndex(name=INDEX, fields=fields, vector_search=vs))
print(f"Index '{INDEX}' ready (vector dimensions: {DIM})")

# 2. Upload documents (like adding list items)
sc = SearchClient(ENDPOINT, INDEX, cred)
sc.upload_documents([{"id": str(i), "title": t, "content": c, "contentVector": v}
                     for i, ((t, c), v) in enumerate(zip(docs, vecs))])
print("Uploaded 6 documents. Waiting for indexing...\n")
time.sleep(3)

# 3. Compare search types
def show(label, results):
    hits = [f"{r['title']} ({r['@search.score']:.3f})" for r in results]
    print(f"  {label:<8}-> {', '.join(hits) if hits else 'NO RESULTS'}")

def compare(q):
    qv = embed([q])[0]
    vq = VectorizedQuery(vector=qv, k_nearest_neighbors=2, fields="contentVector")
    print(f"Q: {q}")
    show("Keyword", sc.search(search_text=q, top=2, select=["title"]))
    show("Vector", sc.search(search_text=None, vector_queries=[vq], top=2, select=["title"]))
    show("Hybrid", sc.search(search_text=q, vector_queries=[vq], top=2, select=["title"]))
    print()

for q in ["I misplaced my company computer",   # meaning -> vector wins
          "POL-IT-004",                        # exact code -> keyword wins
          "Can I claim beer on a trip?"]:      # mixed
    compare(q)

print("Try your own (type 'exit' to quit)")
while (q := input("You: ")) != "exit":
    compare(q)
