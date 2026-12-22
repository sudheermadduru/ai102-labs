# Azure AI Labs – AI-102 Journey

Hands-on labs building AI solutions on **Microsoft Foundry and Azure OpenAI**, as part of my move from Microsoft 365 / Power Platform delivery (19+ years) into **Data & AI Solutions Architecture**.

## Labs
| Day | Lab | Skills |
|---|---|---|
| 1 | Azure AI foundations | Foundry project setup, cost control, RAG concepts |
| 2 | [Chat app with memory](day2_chat.py) | Azure OpenAI v1 API, system prompts, token usage |
| 3 | [Email triage to JSON](day3_triage.py) | Prompt engineering, structured outputs, JSON schema, enums |
| 4 | [Semantic vs keyword search](day4_search.py) | Embeddings, cosine similarity, relevance threshold, multilingual limits |
| 5 | [RAG HR assistant with citations](day5_rag.py) | Retrieval + generation, grounding prompt, citations, top-K, threshold fallback |
| 6 | [Azure AI Search: keyword vs vector vs hybrid](day6_search.py) | Index schema, HNSW vector field, hybrid RRF, analyzer limits |
| 7 | [Production RAG: AI Search + semantic ranker](day7_rag_search.py) | Hybrid + semantic re-ranking, threshold tuning from data, grounded answers |
| 8 | [Foundry Agent: HR policy agent (portal)](notes/Day08-notes.md) | No-code agent: file search, code interpreter, traces showing the agent choosing its own tools; versioning lessons |
| 9 | [Coded agent with custom actions](day9_agent.py) | Function calling, agent loop, human approval, code-level security, tool design |
| 10 | [Responsible AI: Content Safety + guardrails](day10_safety.py) | Prompt Shields (direct + indirect), text moderation limits, Foundry guardrails, safe escalation |
| 11 | [Language, Translator & Speech pipeline](day11_language.py) | Translate-first multilingual analysis, sentiment, key phrases, PII masking, Telugu text-to-speech |
| 12 | [Vision + Document Intelligence: expense check](day12_docs.py) | Image captions & OCR, prebuilt invoice extraction, confidence thresholds, policy rules, human review |
| 13 | [Keyless auth + monitoring](day13_keyless.py) | Entra ID tokens, least-privilege RBAC, managed identity pattern, token metrics by deployment |
| 14 | [Evaluation pipeline: go/no-go](day14_eval.py) | Test set (happy path + off-topic + jailbreak + safety), rule checks + AI-as-judge groundedness, pass-rate gate (100% vs 60%) |
| 16 | [Pull-model RAG pipeline + layout extraction](day16_layout.py) | Indexer + skillset + integrated vectorization from Blob, managed identity, permission-based result filtering, Document Intelligence layout to Markdown |

## Tech
Microsoft Foundry (Agents, Guardrails) · Azure OpenAI · Azure AI Search (hybrid + semantic ranker) · Indexers & skillsets (integrated vectorization)· Azure AI Content Safety · Azure AI Language · Azure AI Translator · Azure AI Speech · Azure AI Vision · Azure AI Document Intelligence · Microsoft Entra ID (RBAC) · Azure Monitor · Python · Azure CLI · Cloud Shell

## Notes
Learning notes in [/notes](notes/)

---
Certifications: Azure Solutions Architect Expert · Azure DevOps Engineer · PMP · *AI-103 (in progress)*
