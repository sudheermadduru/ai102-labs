import os, json, csv
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["AOAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
    api_key=os.environ["AOAI_KEY"],
)
dep = os.environ["AOAI_DEPLOYMENT"]

# The JSON "contract" - like the columns of a SharePoint list
schema = {
    "name": "ticket",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {
            "requester": {"type": "string"},
            "category": {"type": "string", "enum": ["Access", "Bug", "Data request", "How-to", "Other"]},
            "priority": {"type": "string", "enum": ["P1", "P2", "P3"]},
            "sentiment": {"type": "string", "enum": ["positive", "neutral", "negative"]},
            "summary": {"type": "string"},
        },
        "required": ["requester", "category", "priority", "sentiment", "summary"],
        "additionalProperties": False,
    },
}

system = """You triage IT support emails for a SharePoint and Power Platform team.
Priority rules:
- P1: business stopped OR many users blocked
- P2: one user blocked from their work
- P3: question, request or minor issue
Summary: max 15 words."""

emails = [
    "Hi team, the Finance SharePoint site is down for the whole department and month-end close is today!! Please fix ASAP. - Priya",
    "Hello, could you give me edit access to the Marketing list? Thanks, Arjun",
    "Hi, how do I add a new column to my Power App gallery? No rush. Regards, Meena",
    "Urgent: the leave-approval Power Automate flow is failing for 200 employees since morning. - Ravi",
]

rows = []
for e in emails:
    r = client.chat.completions.create(
        model=dep,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": e}],
        response_format={"type": "json_schema", "json_schema": schema},
        max_completion_tokens=2000,
    )
    data = json.loads(r.choices[0].message.content)
    print(json.dumps(data, indent=2))
    rows.append(data)

with open("tickets.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print("\nSaved tickets.csv")
