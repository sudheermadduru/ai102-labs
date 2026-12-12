# Day 8 – First Foundry Agent (portal, no code)

## What I built
**HR-Policy-Agent** in Microsoft Foundry
- Model: chat-mini (gpt-6-luna)
- Knowledge: File search over Contoso_HR_Policies.txt (Foundry auto-created a vector index)
- Tools: Code interpreter
- Removed Web search: data would leave the Azure compliance boundary and break grounding

## Agent = model + instructions + tools + threads

## Trace for "9 days used + 6-day holiday, how many left?"
| Step | Tool | What happened |
|---|---|---|
| 1 | file_search | Found Leave policy (24 days) |
| 2 | code_interpreter | Input `24-9-6` -> Output `9` |
| 3 | message | Answer + citation (POL-LV-002) |

The agent **chose the tools itself**. In my Day 7 Python RAG app I coded every step.

## Test results
- WFH 3 days: [result]
- Canteen menu: [result]
- Cricket poem (prompt injection): [result]

## Lessons
- Cost: ~6–7k tokens per answer (retrieved chunks + reasoning tokens)
- Observability: connect Application Insights for full traces in production
- Copilot Studio in the Accenture tenant was blocked by DLP + zero credits → real governance example

## Foundry Agents vs Copilot Studio
| Foundry (pro-code) | Copilot Studio (low-code) |
|---|---|
| Instructions | Instructions |
| File search / AI Search | Knowledge |
| Functions / OpenAPI / Logic Apps | Tools / Power Automate flows |
| Threads | Conversations |

## Interview: RAG chatbot vs AI agent, and keeping agents safe
[Your answer here]
