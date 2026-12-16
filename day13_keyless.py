from azure.identity import DefaultAzureCredential
from openai import OpenAI

ENDPOINT = "https://sudheer-ai102-resource.openai.azure.com/openai/v1/"

# 1. Get an Entra ID token - NO API KEY ANYWHERE
cred = DefaultAzureCredential()          # in Cloud Shell = you; in Azure = the app's managed identity
token = cred.get_token("https://cognitiveservices.azure.com/.default")
print(f"Got Entra ID token (expires in ~{(token.expires_on - __import__('time').time())/60:.0f} min)")

# 2. Use the token instead of a key
client = OpenAI(base_url=ENDPOINT, api_key=token.token)
r = client.chat.completions.create(
    model="chat-mini",
    messages=[{"role": "user", "content": "In one sentence: why is keyless auth safer than API keys?"}],
    max_completion_tokens=1000,
)
print("AI:", r.choices[0].message.content)