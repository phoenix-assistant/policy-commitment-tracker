# Policy Commitment Tracker

## One-Line Pitch
Git diff for AI company promises — track what labs committed to vs. what they actually shipped.

---

## Problem

**Who:** AI safety researchers, journalists, regulators, policy analysts, advocacy groups

**Pain Level:** HIGH — AI labs make public commitments that quietly change or go unfulfilled. No systematic tracking exists.

**Quantification:**
- OpenAI's charter has been edited 5+ times without public changelog
- Anthropic's RSP has had 3 major revisions since launch
- Google's AI Principles have "evolved" with no diff available
- Journalists spend weeks reconstructing "what did they promise?" timelines
- Senate hearings cite outdated/incorrect policy positions

**Concrete Examples:**
- OpenAI: "We will not develop AGI for profit" → Now a capped-profit company
- Anthropic: RSP commitments on capability thresholds → Thresholds adjusted
- Google: "AI Principles" exclusions → Quietly resumed defense contracts
- Meta: "Open source everything" → Llama license restrictions

**Current Workarounds:**
- Wayback Machine (manual, incomplete)
- Twitter threads from researchers (scattered)
- Individual journalist investigations (not systematic)
- Academic papers (months/years delayed)

---

## Solution

**What:** Public archive and diff tool for AI policy documents:
1. **Document Archive:** Every version of RSPs, charters, terms of service, safety commitments
2. **Visual Diff:** Side-by-side comparison showing additions, deletions, changes
3. **Commitment Extraction:** NLP to identify specific, falsifiable promises
4. **Accountability Timeline:** "Promise made" → "Promise status" tracker
5. **Alert System:** Notify when documents change

**How:**
1. **Automated Scraping:** Monitor policy pages, capture snapshots
2. **Version Control:** Git-style history for every document
3. **NLP Analysis:** Extract commitments, deadlines, quantifiable claims
4. **Community Annotation:** Researchers flag important changes
5. **Public API:** Structured data for journalists, researchers

---

## Why Now

1. **Accountability Moment:** Post-OpenAI drama, public demanding transparency
2. **Regulatory Pressure:** EU AI Act requires documented commitments — diffs become evidence
3. **Election Year:** AI policy is political, journalists need fast fact-checking
4. **Researcher Departures:** Whistleblowers citing broken promises — need receipts
5. **No Tool Exists:** Wayback Machine is manual, no one does AI-specific policy tracking

---

## Market Landscape

**TAM:** $500M (policy research tools, compliance software)
**SAM:** $50M (AI-specific policy/compliance research)
**SOM:** $5M (AI accountability niche)

### Competitors & Gaps

| Competitor | What They Do | Gap |
|------------|--------------|-----|
| **Wayback Machine** | General web archiving | Manual, no diff, no analysis |
| **GovTrack** | Legislative tracking | No corporate policies |
| **PolicyTracker** | Telecom regulation | Wrong industry |
| **AI Index (Stanford)** | Annual AI reports | Not real-time, no commitments |
| **AIID (AI Incident Database)** | Tracks AI harms | Not policy-focused |
| **Diffchecker** | Generic diff tool | No archiving, no AI focus |

**No one** tracks AI company policy documents with versioning and accountability analysis.

---

## Competitive Advantages

1. **Historical Archive:** Data collected now is unreplicable later — time-based moat
2. **Credibility:** Open, transparent methodology builds trust with researchers/journalists
3. **Network Effects:** Researchers contribute annotations → richer dataset → more researchers
4. **Citation Lock-in:** Academic papers cite our data → permanent references
5. **Regulatory Relationships:** Become the source regulators trust → defensible position

---

## Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Data Collection                          │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐ │
│  │ Scheduled │  │ Wayback   │  │ Community │  │ Manual   │ │
│  │ Scraper   │  │ Import    │  │ Submissions│ │ Upload   │ │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘  └────┬─────┘ │
└────────┼──────────────┼──────────────┼─────────────┼────────┘
         │              │              │             │
         ▼              ▼              ▼             ▼
┌─────────────────────────────────────────────────────────────┐
│                Document Processing Pipeline                  │
│  - HTML → Clean text  - Diff generation  - Commitment NER   │
│  - Deduplication      - Change detection - Classification   │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Database (Postgres + Git-like storage)         │
│  Documents ──── Versions ──── Diffs ──── Commitments        │
│      │             │            │             │              │
│  Companies ─── Annotations ─── Alerts ─── Users             │
└─────────────────────────┬───────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    ┌──────────┐   ┌──────────┐   ┌──────────┐
    │ Public   │   │ API      │   │ Alert    │
    │ Website  │   │ (REST/   │   │ System   │
    │ (Next.js)│   │ GraphQL) │   │ (Email)  │
    └──────────┘   └──────────┘   └──────────┘
```

**Stack:**
- **Frontend:** Next.js, Monaco Editor for diff views
- **Backend:** Python (FastAPI), Celery for scheduled scraping
- **Database:** Postgres with JSONB for document versions
- **NLP:** spaCy + custom models for commitment extraction
- **Diff Engine:** Custom semantic diff (not just text diff)
- **Storage:** S3 for raw HTML snapshots
- **Infrastructure:** Vercel + Railway

---

## Build Plan

### Phase 1: MVP (Months 1-3)
- Track 10 companies: OpenAI, Anthropic, Google DeepMind, Meta, Microsoft, xAI, Mistral, Cohere, Amazon, Apple
- 5 document types: Safety policies, Terms of Service, Charters, RSPs, AI principles
- Import historical versions from Wayback Machine
- Basic diff viewer (text-based)
- Email alerts for changes
- **Goal:** 500 users, 5 journalist citations

### Phase 2: Expand (Months 4-8)
- Commitment extraction NLP
- "Promise tracker" feature (specific claims → status)
- API access for researchers
- Community annotations
- Expand to 50+ companies, 20+ document types
- **Goal:** 5,000 users, 50 API customers

### Phase 3: Authority (Months 9-18)
- Semantic diff (understand meaning, not just words)
- Predictive alerts ("this language usually precedes policy change")
- Government/regulatory partnerships
- Academic collaboration (cite in papers)
- Annual "AI Accountability Report"
- **Goal:** $500K ARR, testimony at Congressional hearings

---

## Risks & Challenges

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **Companies block scraping** | MEDIUM | MEDIUM | Use Wayback, community submissions, manual backup |
| **Legal threats (copyright)** | LOW | HIGH | Fair use for research/journalism, get legal counsel |
| **Low public interest** | MEDIUM | MEDIUM | Time launches to news cycles, partner with journalists |
| **Accuracy challenges** | MEDIUM | HIGH | Community verification, clear sourcing |
| **Sustainability** | HIGH | MEDIUM | Foundation funding, public benefit corp structure |
| **Bigger player copies** | LOW | LOW | They won't — too niche, not profitable enough |

---

## Monetization

### Revenue Model

**Core Product: Free** (public good, builds trust)

**Premium Features:**
- **API Access:** $200-1,000/month for researchers, journalists
- **Custom Alerts:** $50/month for specific document monitoring
- **Enterprise Reports:** $5,000-20,000 for custom analysis

**Foundation Funding:**
- Open Philanthropy, Omidyar Network, Mozilla Foundation
- Academic grants (NSF, etc.)
- Journalism grants (Knight Foundation, etc.)

### Path to $1M ARR

| Source | Count | Amount | Revenue |
|--------|-------|--------|---------|
| API subscriptions | 100 | $5,000/year | $500,000 |
| Foundation grants | 5 | $50,000 | $250,000 |
| Enterprise reports | 20 | $10,000 | $200,000 |
| Custom alerts (individuals) | 500 | $100/year | $50,000 |
| **Total** | | | **$1,000,000** |

**Customer Math:**
- 50+ policy research orgs globally → 2 API customers each = 100
- AI safety funding is $100M+/year → $250K in grants is 0.25%
- 20 enterprise reports = 1-2/month at news outlets, think tanks

**Note:** This is a public goods project. Optimize for impact, not pure profit. Hybrid model (free core + premium features + grants) is sustainable.

---

## Verdict

### 🟢 BUILD

**Reasoning:**

1. **Urgent need** — OpenAI drama showed public wants accountability receipts
2. **No competition** — Literally no one does this systematically
3. **Timing perfect** — Regulatory pressure, election year, journalist demand
4. **Low technical risk** — Scraping + diff is well-understood
5. **Data moat compounds** — Archive started today is unreplicable in 2 years
6. **Impact > profit** — Even if revenue is modest, influence is high

**Key Success Factors:**
- Launch before next major AI controversy (they happen monthly)
- Partner with 2-3 prominent journalists for credibility
- Get cited in one major news story within 6 months

**Why This Over AI Governance Tracker?**
- More defensible (documents are public, people data is harder)
- Clearer use case (journalists can use immediately)
- Lower legal risk (fair use for policy analysis)
- Faster to MVP (just scrape + diff)

**First Step:** Scrape OpenAI, Anthropic, and Google DeepMind policy pages. Import Wayback history. Build simple diff viewer. Ship in 3 weeks.
