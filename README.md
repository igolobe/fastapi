 ## Banking GenAI Reference (FastAPI)
 
 This repository is a **starter reference implementation** for building **banking-grade Generative AI** services with:
 
 - **RAG (Retrieval-Augmented Generation)**: ingestion + retrieval + grounded answer generation with citations
 - **Enterprise guardrails**: PII redaction hooks, audit logging, correlation IDs, configuration management
 - **Pluggable components**: swap retriever/vector store and LLM providers without changing API contracts
 
 ### What you get
 
 - **API**: FastAPI service with `/healthz`, `/v1/rag/ingest`, `/v1/rag/query`
- **Support co-pilot**: `/v1/support/reply` for customer-support style grounded replies + next-best-actions
 - **Retrieval**: default local BM25 retriever (no external model required)
 - **LLM**: default “safe stub” LLM (returns grounded synthesis); optional external LLM via provider interface
 - **Governance hooks**: PII redaction (regex-based baseline), audit trail records, prompt templates
 
 ### Run locally
 
 Install (pip):
 
 ```bash
 python -m pip install -e ".[dev]"
 ```
 
 Start:
 
 ```bash
 uvicorn app.main:app --reload --app-dir src/python
 ```
 
 Quick test:
 
 ```bash
 curl -s localhost:8000/healthz
 ```
 
 Ingest documents:
 
 ```bash
 curl -s localhost:8000/v1/rag/ingest \
   -H 'content-type: application/json' \
   -d '{
     "documents": [
       {"doc_id":"policy-1","title":"KYC Policy","text":"KYC requires identity verification and risk-based screening."},
       {"doc_id":"fraud-1","title":"Fraud Signals","text":"Fraud monitoring uses velocity checks, device fingerprinting, and behavioral analytics."}
     ]
   }'
 ```
 
 Query with citations:
 
 ```bash
 curl -s localhost:8000/v1/rag/query \
   -H 'content-type: application/json' \
   -d '{"query":"How do we approach KYC and fraud monitoring?"}'
 ```

 Customer-support co-pilot:

 ```bash
 curl -s localhost:8000/v1/support/reply \
   -H 'content-type: application/json' \
   -d '{
     "conversation": [
       {"role":"user","content":"I think my card was stolen and there is a fraud transaction."}
     ],
     "customer_tier":"retail",
     "locale":"en-US"
   }'
 ```
 
 ### Enterprise architecture notes (high level)
 
 - **Policy boundary**: every user input and retrieved chunk can be passed through governance checks (PII, toxicity, policy)
 - **Audit trail**: record query metadata (not raw secrets), retrieval IDs, model config, and response hashes
 - **Provider isolation**: keep LLM provider calls behind an interface; centralize retries/timeouts and egress control
 - **Evaluation**: add offline evaluation (retrieval recall@k, groundedness heuristics) before production rollout
