# Day 1 – Azure AI Foundations

## What I set up
- Azure budget alert (₹1,000/month, alert at 80%)
- Resource group: rg-ai102-lab (East US)
- Microsoft Foundry project: sudheer-ai102

## Three types of Azure AI
| Type | Service | Example |
|---|---|---|
| Pre-built AI | Azure AI services | [e.g. extract invoice fields] |
| Generative AI | Foundry models (GPT) | [e.g. summarise a report] |
| RAG / Agents | AI Search + Agent Service / Copilot Studio | [e.g. HR policy bot] |

## RAG in my own words
1. [User asks a question...]
2. [AI Search finds...]
3. [GPT answers using...]

## Where I would use RAG
1. [Use case 1 – e.g. Unilever: ...]
2. [Use case 2 – e.g. NHS: ...]
3. [Use case 3 – e.g. Accenture: ...]

## Key terms
- **Token:** [...]
- **Embedding:** [...]
- **Grounding:** [...]
- **Hallucination:** [...]

---

# Day 2 – First AI app

## What I built
Python chat app calling my GPT deployment (`chat-mini`, gpt-6-luna, Global Standard) with conversation memory.

## What I learned
- Model vs deployment: [...]
- System message controls behaviour (pirate test!)
- Prompt tokens grew 38 → 143 because history is resent every call
- Reasoning models use hidden "thinking" tokens → higher cost
- Fix for growing cost: [trim / summarise history...]
