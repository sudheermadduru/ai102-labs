import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["AOAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
    api_key=os.environ["AOAI_KEY"],
)
deployment = os.environ["AOAI_DEPLOYMENT"]

messages = [{"role": "system", "content": "You are a helpful Azure mentor for a SharePoint and Power Platform expert. Answer only in Telugu, in max 5 lines."}]

print("Chat with your model (type 'exit' to quit)\n")
while True:
    q = input("You: ")
    if q.lower() == "exit":
        break
    messages.append({"role": "user", "content": q})
    resp = client.chat.completions.create(
        model=deployment,
        messages=messages,
        max_completion_tokens=2000,
    )
    answer = resp.choices[0].message.content
    messages.append({"role": "assistant", "content": answer})
    print(f"\nAI: {answer}")
    u = resp.usage
    print(f"[tokens -> prompt: {u.prompt_tokens}, answer: {u.completion_tokens}, total: {u.total_tokens}]\n")
