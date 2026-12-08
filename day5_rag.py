import os, math
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["AOAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
    api_key=os.environ["AOAI_KEY"],
)
CHAT = os.environ["AOAI_DEPLOYMENT"]
EMB = os.environ["AOAI_EMBED"]

TOP_K = 2          # how many policies to send to GPT
THRESHOLD = 0.30   # minimum similarity (from Day 4)

docs = {
    "Remote work policy": "Employees may work from home up to two days per week with manager approval. Fridays are allowed if the team agrees.",
    "Leave policy": "Staff get 24 days of paid annual leave per year. Sick leave needs a doctor's note after 3 consecutive days.",
    "Expense policy": "Travel and meal costs are reimbursed within 30 days when receipts are submitted. Alcohol is not reimbursed.",
    "IT security policy": "Passwords must be changed every 90 days. MFA is mandatory for all accounts.",
    "Laptop policy": "Lost or stolen laptops must be reported to the service desk within 24 hours. A police report is required for theft.",
    "Training policy": "Each employee has a yearly budget of Rs 50,000 for certifications such as Azure exams. Manager approval is needed.",
}

SYSTEM = """You are the HR policy assistant for Contoso.
Rules:
- Answer ONLY using the numbered sources provided.
- After each fact, cite its source like [1].
- If the sources do not contain the answer, reply exactly:
  "I couldn't find this in our HR policies. Please contact HR."
- Keep answers under 4 sentences."""

def embed(texts):
    r = client.embeddings.create(model=EMB, input=texts)
    return [d.embedding for d in r.data]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

# 1. Index once
names = list(docs)
vecs = embed(list(docs.values()))

# 2. Retrieve
def retrieve(q):
    qv = embed([q])[0]
    ranked = sorted(((n, cosine(qv, v)) for n, v in zip(names, vecs)), key=lambda x: -x[1])
    return [(n, s) for n, s in ranked[:TOP_K] if s >= THRESHOLD]

# 3 + 4. Augment and generate
def ask(q):
    hits = retrieve(q)
    if not hits:
        print("AI: I couldn't find this in our HR policies. Please contact HR.")
        print("    [No source above threshold - GPT was NOT called, cost saved]\n")
        return
    context = "\n".join(f"[{i}] {n}: {docs[n]}" for i, (n, _) in enumerate(hits, 1))
    r = client.chat.completions.create(
        model=CHAT,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {q}"},
        ],
        max_completion_tokens=2000,
    )
    print(f"AI: {r.choices[0].message.content}")
    print("Sources: " + ", ".join(f"[{i}] {n} ({s:.2f})" for i, (n, s) in enumerate(hits, 1)))
    print(f"[tokens: {r.usage.total_tokens}]\n")

print("Contoso HR Assistant (type 'exit' to quit)\n")
while (q := input("You: ")) != "exit":
    ask(q)
