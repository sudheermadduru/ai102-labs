import os, math
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["AOAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
    api_key=os.environ["AOAI_KEY"],
)
EMB = os.environ["AOAI_EMBED"]

# Our tiny "SharePoint library" of HR policies
docs = {
    "Remote work policy": "Employees may work from home up to two days per week with manager approval.",
    "Leave policy": "Staff get 24 days of paid annual leave; sick leave needs a doctor's note after 3 days.",
    "Expense policy": "Travel and meal costs are reimbursed within 30 days when receipts are submitted.",
    "IT security policy": "Passwords must be changed every 90 days and MFA is mandatory for all accounts.",
    "Laptop policy": "Lost or stolen laptops must be reported to the service desk within 24 hours.",
    "Training policy": "Each employee has a yearly budget for certifications such as Azure exams.",
}

def embed(texts):
    r = client.embeddings.create(model=EMB, input=texts)
    return [d.embedding for d in r.data]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

STOP = {"i", "my", "a", "the", "can", "do", "on", "from", "what", "for", "to", "of", "who", "now", "and", "is", "how"}
def words(t):
    for ch in "?.,;!'":
        t = t.replace(ch, " ")
    return {w for w in t.lower().split() if w not in STOP}

def keyword_search(q):
    scores = {n: len(words(q) & words(t)) for n, t in docs.items()}
    best = max(scores, key=scores.get)
    return (best, scores[best]) if scores[best] > 0 else ("NO MATCH", 0)

# 1. Index: embed every document once
names = list(docs)
vecs = embed(list(docs.values()))
print(f"Each text becomes {len(vecs[0])} numbers. First 5: {[round(v, 3) for v in vecs[0][:5]]}\n")

# 2. Search
def search(q):
    qv = embed([q])[0]
    ranked = sorted(((n, cosine(qv, v)) for n, v in zip(names, vecs)), key=lambda x: -x[1])
    if ranked[0][1] < 0.30:
        print(f"Q: {q}\n  Vector search  -> NO CONFIDENT MATCH (best {ranked[0][1]:.3f})\n")
        return
    kw, kw_hits = keyword_search(q)
    print(f"Q: {q}")
    print(f"  Vector search  -> {ranked[0][0]}  (similarity {ranked[0][1]:.3f})")
    print(f"  2nd best       -> {ranked[1][0]}  (similarity {ranked[1][1]:.3f})")
    print(f"  Keyword search -> {kw}  (matching words: {kw_hits})\n")

for q in ["Can I do my job from my house on Friday?",
          "Who pays for my AI-102 exam?",
          "I misplaced my company computer, what now?"]:
    search(q)

print("Now try your own questions (type 'exit' to quit)")
while (q := input("You: ")) != "exit":
    search(q)
