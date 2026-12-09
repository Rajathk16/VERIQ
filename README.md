# VERIQ — Turning Market Data into Verified Intelligence

> **Built by Team `BLACK_LOTUS`** · Goa Buildathon 2027 · Sahyadri College of Engineering and Management  
> **GitHub:** https://github.com/Rajathk16/VERIQ · **Demo Video:** [Watch Demo](https://drive.google.com/file/d/1hwc8BfDMZZsjzkhRBfzQp4xW8nP7CIl_/view?usp=drive_link)

VERIQ is a hybrid **cross-market AI research and verification platform** that unites cryptocurrency markets (`BTC`, `ETH`), equities (`AAPL`, `NVDA`), public Ethereum on-chain activity, and financial news into a single evidence-backed intelligence report—then anchors each report's **SHA-256** hash onto an **EVM-compatible testnet** so anyone can verify that the report has not been tampered with.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Solution Overview](#solution-overview)
3. [System Architecture](#system-architecture)
4. [Tech Stack](#tech-stack)
5. [How We Build VERIQ (Step-by-Step Implementation Guide)](#how-we-build-veriq-step-by-step-implementation-guide)
   - [Proposed Repository Structure](#proposed-repository-structure)
   - [Step 1: Layer 1 — Market & Blockchain Data Collection](#step-1-layer-1--market--blockchain-data-collection)
   - [Step 2: Layer 2 — Quantitative Signal Engine (Python + Pandas)](#step-2-layer-2--quantitative-signal-engine-python--pandas)
   - [Step 3: Layer 3 — Multi-Agent Intelligence (LangGraph)](#step-3-layer-3--multi-agent-intelligence-langgraph)
   - [Step 4: Report Persistence & Canonical SHA-256 Hashing](#step-4-report-persistence--canonical-sha-256-hashing)
   - [Step 5: Blockchain Anchoring & Verification (Solidity + ethers.js)](#step-5-blockchain-anchoring--verification-solidity--ethersjs)
   - [Step 6: API Gateway (Node.js / Express) & Frontend (React + Tailwind CSS)](#step-6-api-gateway-nodejs--express--frontend-react--tailwind-css)
6. [End-to-End Analysis Lifecycle](#end-to-end-analysis-lifecycle)
7. [Environment Configuration & Local Setup](#environment-configuration--local-setup)
8. [Pilot Metrics & Roadmap](#pilot-metrics--roadmap)
9. [Data Sources & Research References](#data-sources--research-references)
10. [Team](#team)

---

## Problem Statement

Crypto and equity market participants face four core challenges when researching market moves:

1. **Fragmented Market Data:** Crypto prices, stock performance, blockchain transactions, and financial news live in disconnected platforms.
2. **Lack of Cross-Market Context:** Moves in one asset class often correlate with or affect another, yet standard tools do not compare crypto and equities in one unified workflow.
3. **AI Analysis Without Proofs:** Typical LLM summaries sound authoritative without exposing the underlying data sources, timestamps, or calculations behind each claim.
4. **No Tamper Proof:** Once a market report is exported or shared, there is no cryptographic way to prove its contents and evidence were not modified after generation.

---

## Solution Overview

VERIQ addresses these gaps with a **hybrid intelligence engine**:

- **Cross-Market Comparison:** Analyzes selected crypto assets (`BTC`, `ETH`) alongside equities (`AAPL`, `NVDA`) using price, volume, and rolling volatility metrics.
- **Ask VERIQ (Natural-Language Orchestration):** Users select assets and ask natural-language questions. An AI orchestrator dispatches tasks to specialized **Market**, **On-chain**, **News**, and **Risk** agents.
- **Evidence for Every Finding:** Every insight explicitly cites its **source**, **timestamp**, and **measured metric value**, while communicating uncertainty rather than presenting indicators as guaranteed predictions.
- **On-Chain Report Verification:** A **SHA-256** fingerprint of the final report is registered in a **Solidity** smart contract on an EVM testnet, allowing anyone to verify report integrity against the blockchain record.

---

## System Architecture

```mermaid
flowchart LR
    subgraph Inputs["1. Inputs"]
        M["Crypto & Stock Data\n(BTC, ETH, AAPL, NVDA)"]
        B["Blockchain Activity\n(Ethereum Transfers & Wallets)"]
        N["News & User Query\n(Headlines, Asset Selection, Question)"]
    end

    subgraph Engine["2. VERIQ Intelligence Engine"]
        L1["Layer 1: Data Collector\n(APIs + Timestamps & Source Tags)"]
        L2["Layer 2: Quantitative Engine\n(Python + Pandas Rules & Anomalies)"]
        subgraph Agents["Layer 3: Multi-Agent Orchestrator (LangGraph)"]
            MA["Market Agent\n(Price, Volume, Volatility)"]
            OA["On-chain Agent\n(Wallet & Transfer Signals)"]
            NRA["News & Risk Agents\n(Context, Anomalies, Risk Flags)"]
        end
        SYN["Evidence Synthesizer\n(Findings + Sources + Uncertainty)"]
        HASH["Report Hash & Anchor\n(SHA-256 + Solidity Smart Contract)"]
    end

    subgraph Output["3. User Output"]
        REP["Market Intelligence Report\n(Charts, Insights, Evidence, Risk Notes)"]
        VER["Blockchain Verification\n(Match Report Hash vs On-Chain Record)"]
    end

    M --> L1
    B --> L1
    N --> L1
    L1 --> L2
    L2 --> MA & OA & NRA
    MA & OA & NRA --> SYN
    SYN --> HASH
    HASH --> REP
    REP --> VER
```

---

## Tech Stack

| Layer | Technology | Role in VERIQ |
| :--- | :--- | :--- |
| **Frontend** | React + Tailwind CSS | Asset selection, Ask VERIQ prompt UI, charts, evidence inspector, and verification badge |
| **Backend / Gateway** | Node.js + Express | REST API, request validation, job orchestration, MongoDB persistence, and Web3 signing |
| **Quantitative Engine** | Python + Pandas | Price delta, rolling volatility, volume z-score / deviation rules (no black-box training) |
| **Multi-Agent AI** | LangGraph + LLM API | Dispatches Market, On-chain, News, and Risk agents; synthesizes cited plain-language reports |
| **Database** | MongoDB | Stores raw provenance snapshots, generated reports, report IDs, and tx hashes |
| **Blockchain** | Solidity + `ethers.js` + EVM Testnet | Immutable storage and verification of `(reportId, sha256Hash, timestamp)` |
| **Data Providers** | CoinGecko, Binance, Alpha Vantage, Etherscan, Ethereum RPC | Live & historical prices, OHLCV, news sentiment, and Ethereum transactions |

---

## How We Build VERIQ (Step-by-Step Implementation Guide)

### Proposed Repository Structure

```text
VERIQ/
├── frontend/                 # React + Tailwind CSS web application
│   ├── src/
│   │   ├── components/       # AssetSelector, AskVeriqBar, ReportView, VerifyModal
│   │   └── services/         # API client for backend endpoints
├── backend/                  # Node.js + Express API & blockchain bridge
│   ├── routes/               # /api/analyze, /api/reports/:id, /api/verify
│   ├── models/               # MongoDB schemas (Report, EvidenceSnapshot)
│   └── services/             # Canonical hashing (SHA-256) & ethers.js contract client
├── intelligence/             # Python quantitative + LangGraph multi-agent engine
│   ├── collectors/           # CoinGecko, Binance, Alpha Vantage, Etherscan adapters
│   ├── quant/                # Pandas metrics (returns, rolling volatility, volume spikes)
│   ├── agents/               # Market, On-chain, News, Risk, and Synthesizer nodes
│   └── graph.py              # LangGraph workflow definition
├── contracts/                # Solidity smart contract & deployment scripts
│   ├── contracts/
│   │   └── ReportRegistry.sol
│   └── scripts/              # Deploy & verify on EVM testnet
└── README.md
```

---

### Step 1: Layer 1 — Market & Blockchain Data Collection

Every data point collected in Layer 1 is wrapped in a uniform **provenance envelope** before entering the pipeline so downstream agents never lose track of where a number came from.

1. **Crypto Market Feeds (`BTC`, `ETH`):**
   - Query **CoinGecko API** for spot prices, market capitalization, and 24h/historical volume.
   - Query **Binance API** for granular OHLCV klines and exchange trading activity.
2. **Equity Market & News Feeds (`AAPL`, `NVDA`):**
   - Query **Alpha Vantage API** for historical/intraday stock OHLCV series and financial news/sentiment items.
3. **Public Ethereum & Wallet Activity:**
   - Query **Etherscan API** and an **Ethereum RPC** node for recent large transfers, gas/activity spikes, and tracked wallet movements.
4. **Standardized Provenance Envelope:**
   ```json
   {
     "asset": "ETH",
     "metric": "volume_24h_usd",
     "value": 18420500000,
     "source": "coingecko",
     "fetched_at": "2026-12-09T16:40:00Z"
   }
   ```

---

### Step 2: Layer 2 — Quantitative Signal Engine (Python + Pandas)

Instead of relying on unverified LLM math or opaque ML models, Layer 2 computes deterministic, auditable market signals using **Python + Pandas**:

1. **Price Change Metrics:** Percentage returns across configurable lookback windows (e.g., 1h, 24h, 7d) for `BTC`, `ETH`, `AAPL`, and `NVDA`.
2. **Rolling Volatility:** Rolling standard deviation of log returns over a fixed window to detect regime shifts or turbulence.
3. **Volume Deviation Rules:** Compare current volume against a rolling mean/standard deviation (e.g., z-score threshold) to flag unusual trading spikes.
4. **Cross-Asset Alignment:** Resample crypto and stock timestamps onto a shared UTC index so agents can inspect co-movements and divergence.
5. **Rule-Based Signal Flags:** Emit structured, deterministic alerts (e.g., `ETH_VOLUME_SPIKE`, `NVDA_VOLATILITY_ELEVATED`) with exact numeric thresholds and timestamps.

---

### Step 3: Layer 3 — Multi-Agent Intelligence (LangGraph)

Using **LangGraph**, an orchestrator routes the user's question and Layer 2's quantitative signals across specialized agents:

1. **Market Agent:** Interprets price trends, volume spikes, rolling volatility, and crypto-vs-equity comparisons (`BTC`/`ETH` vs `AAPL`/`NVDA`).
2. **On-chain Agent:** Evaluates Ethereum transaction bursts and notable wallet movements alongside market timing (e.g., checking whether an ETH volume surge coincides with large wallet transfers).
3. **News & Risk Agents:** Correlate flagged timestamps with financial news headlines, highlight market-wide context, and attach explicit risk notes (e.g., liquidity risk, correlation breakdown, conflicting signals).
4. **Evidence Synthesizer & Guardrails:**
   - Merges agent outputs into a structured JSON report.
   - Enforces **citation completeness**: every claim must reference a `source`, `timestamp`, and `metric_value` from Layer 1/2.
   - Enforces **uncertainty framing**: insights are written as evidence-backed observations and risk context—never as guaranteed price predictions.

---

### Step 4: Report Persistence & Canonical SHA-256 Hashing

To guarantee that verification checks the exact report the user reads, the backend serializes the report deterministically before hashing:

1. **Save Report in MongoDB:** Store the generated report payload (`reportId`, `query`, `assets`, `findings`, `evidence`, `limitations`, `createdAt`).
2. **Canonical JSON Serialization:** Sort object keys recursively and strip volatile/non-content metadata (or hash a well-defined `reportPayload` subdocument) so identical content always yields the identical byte sequence.
3. **Compute SHA-256 Fingerprint:**
   ```js
   import crypto from "crypto";

   function hashReport(canonicalReportJson) {
     return "0x" + crypto.createHash("sha256").update(canonicalReportJson, "utf8").digest("hex");
   }
   ```

---

### Step 5: Blockchain Anchoring & Verification (Solidity + ethers.js)

VERIQ anchors the report's SHA-256 digest on an **EVM-compatible testnet** so tampering is immediately detectable.

1. **Smart Contract (`ReportRegistry.sol`):**
   Stores a mapping from `reportId` to `(reportHash, timestamp, publisher)` and emits an event on registration:
   ```solidity
   // SPDX-License-Identifier: MIT
   pragma solidity ^0.8.20;

   contract ReportRegistry {
       struct Anchor {
           bytes32 reportHash;
           uint256 timestamp;
           address publisher;
       }

       mapping(string => Anchor) private anchors;

       event ReportAnchored(string indexed reportId, bytes32 indexed reportHash, uint256 timestamp, address publisher);

       function anchorReport(string calldata reportId, bytes32 reportHash) external {
           require(anchors[reportId].timestamp == 0, "Report already anchored");
           anchors[reportId] = Anchor({
               reportHash: reportHash,
               timestamp: block.timestamp,
               publisher: msg.sender
           });
           emit ReportAnchored(reportId, reportHash, block.timestamp, msg.sender);
       }

       function getAnchor(string calldata reportId) external view returns (bytes32, uint256, address) {
           Anchor memory a = anchors[reportId];
           return (a.reportHash, a.timestamp, a.publisher);
       }
   }
   ```
2. **Registering on Creation (`ethers.js`):**
   After MongoDB persistence, the Express backend signs and sends `anchorReport(reportId, reportHash)` via an EVM testnet RPC provider and saves the returned `txHash` and `contractAddress` alongside the report.
3. **Verifying Integrity (`Verify` Flow):**
   When a user clicks **Verify** (or uploads/opens a shared report):
   - The system recomputes `SHA-256` from the report payload.
   - Calls `getAnchor(reportId)` on the smart contract via `ethers.js`.
   - Compares `computedHash === onChainHash` and displays **Verified** (with block timestamp & explorer link) or **Tampered / Unregistered**.

---

### Step 6: API Gateway (Node.js / Express) & Frontend (React + Tailwind CSS)

1. **Express API Endpoints:**
   - `POST /api/analyze` — Accepts `{ assets, question }`, triggers the Python/LangGraph engine, hashes the report, anchors it on-chain, and returns the report + `txHash`.
   - `GET /api/reports/:id` — Fetches a stored report and its provenance citations from MongoDB.
   - `POST /api/verify` — Accepts a report JSON or `reportId`, recomputes its SHA-256 digest, and verifies it against the Solidity contract.
2. **React + Tailwind CSS Interface:**
   - **Workspace View:** Select among `BTC`, `ETH`, `AAPL`, and `NVDA`, inspect synchronized price/volume/volatility charts, and enter natural-language queries in **Ask VERIQ**.
   - **Evidence Panel:** Expand any finding to inspect exact data sources, UTC timestamps, and metric values.
   - **Verification Panel:** View the report's SHA-256 hash, EVM testnet transaction hash, and live on-chain verification status.

---

## End-to-End Analysis Lifecycle

Every single VERIQ analysis follows five deterministic stages:

1. **Ask** — User selects target crypto/stock assets and submits a question.
2. **Collect** — Layer 1 fetches live/historical market data, Ethereum activity, and news with source & timestamp tags.
3. **Analyse** — Layer 2 computes quantitative metrics and flags anomalies; Layer 3 agents investigate and synthesize cited findings.
4. **Anchor** — Backend computes the canonical SHA-256 hash and registers `(reportId, hash, timestamp)` on an EVM testnet.
5. **Verify** — Users or third parties re-hash any report and confirm integrity against the immutable on-chain record.

---

## Environment Configuration & Local Setup

> **Note:** The repository is currently being populated ([see repo status](https://github.com/Rajathk16/VERIQ)). The environment variables and startup workflow below reflect the planned stack.

### Prerequisites

- **Node.js** (v18+) & `npm`
- **Python** (3.10+) & `pip` / `venv`
- **MongoDB** (local instance or MongoDB Atlas URI)
- **EVM Testnet RPC URL** & funded testnet wallet private key (for anchoring)
- API Keys: **CoinGecko**, **Alpha Vantage**, **Etherscan**, **Binance** (optional for public endpoints), and your **LLM Provider**

### Example `.env`

```env
# Server & Database
PORT=5000
MONGODB_URI=mongodb://localhost:27017/veriq
INTELLIGENCE_SERVICE_URL=http://localhost:8000

# Market & On-Chain Data APIs
COINGECKO_API_KEY=your_coingecko_key
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
ETHERSCAN_API_KEY=your_etherscan_key
BINANCE_API_KEY=your_binance_key

# LLM & LangGraph
LLM_API_KEY=your_llm_api_key

# Blockchain Anchoring (EVM Testnet)
EVM_RPC_URL=https://your-evm-testnet-rpc
DEPLOYER_PRIVATE_KEY=0x...
REPORT_REGISTRY_ADDRESS=0x...
```

### Running the Services

1. **Deploy the Smart Contract** (`contracts/`): Compile `ReportRegistry.sol` (e.g., via Hardhat/Foundry), deploy to your EVM testnet, and set `REPORT_REGISTRY_ADDRESS`.
2. **Start the Intelligence Service** (`intelligence/`): Create a Python virtual environment, install `pandas`, `langgraph`, and HTTP/LLM dependencies, and launch the analytics & agent service.
3. **Start the Backend API** (`backend/`): Install Node dependencies and start the Express server.
4. **Start the Frontend** (`frontend/`): Install dependencies and run the React + Tailwind dev server.

---

## Pilot Metrics & Roadmap

### Pilot Evaluation Metrics

- Time to generate an end-to-end report
- Percentage of report findings backed by explicit source documents & timestamps
- Data freshness / currency across market and on-chain feeds
- On-chain hash registration and verification success rate
- User-perceived clarity and trust

### Scaling Roadmap

1. **MVP — Prove the Workflow:** Support `BTC`, `ETH`, `AAPL`, and `NVDA`, core multi-agent analysis, and EVM testnet report verification.
2. **Expand — Grow Usage:** Add more assets, automated anomaly alerts, team workspaces, saved reports, and stronger data-quality checks.
3. **Integrate — Scale the Platform:** Support additional blockchains, institutional data feeds, partner APIs, and enterprise audit trails.

---

## Data Sources & Research References

### Data Sources

- **CoinGecko API** ([coingecko.com/en/api](https://www.coingecko.com/en/api)) — Real-time & historical cryptocurrency prices, market cap, and volume
- **Alpha Vantage API** ([alphavantage.co](https://www.alphavantage.co)) — Stock market OHLCV data, historical prices, and financial news sentiment
- **Etherscan API** ([etherscan.io](https://etherscan.io)) — Ethereum transactions, wallet activity, and on-chain data
- **Binance API** ([developers.binance.com](https://developers.binance.com)) — Cryptocurrency exchange market data and trading activity
- **Ethereum Developer Docs** ([ethereum.org/developers](https://ethereum.org/developers)) — Smart contracts, transactions, and decentralized verification

### Research References

- **FinBERT (2019):** *Financial Sentiment Analysis with Pre-trained Language Models* — Dogu Araci ([arXiv:1908.10063](https://arxiv.org/abs/1908.10063))
- **Bitcoin's Edge (2025):** *Embedded Sentiment in Blockchain Transactional Data* ([arXiv:2504.13598](https://arxiv.org/abs/2504.13598))
- **Financial Sentiment Analysis (2023):** *FinBERT-based sentiment analysis and stock movement prediction* ([MDPI 2075-1680/12/9/835](https://www.mdpi.com/2075-1680/12/9/835))
- **Blockchain-Based Data Auditing (2025):** *A framework for dynamic blockchain-based data auditing* ([ScienceDirect S1467089525000132](https://www.sciencedirect.com/science/article/abs/pii/S1467089525000132))

---

## Team

**Team Name:** `BLACK_LOTUS`  
**Institution:** Sahyadri College of Engineering and Management

| Role | Name | Contact |
| :--- | :--- | :--- |
| **Team Leader** | Rajath K | `rajathkjogi01@gmail.com` · `7975093138` |
| **Member 2** | Gahan Shetty | — |
| **Member 3** | Sathvik V Shetty | — |
