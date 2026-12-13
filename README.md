---
license: cc-by-nc-4.0
task_categories:
- tabular-classification
- question-answering
- feature-extraction
language:
- ko
- en
tags:
- travel-shopping
- price-comparison
- customs-duty
- arbitrage
- ai-agents
- mcp
- e-commerce
size_categories:
- 1K<n<10K
pretty_name: TripBada Open Travel-Shopping & Customs Arbitrage DB
configs:
- config_name: default
  default: true
  data_files:
  - split: train
    path: data/tripbada_catalog.csv
- config_name: corridors
  data_files:
  - split: train
    path: data/corridors_summary.json
- config_name: origins
  data_files:
  - split: train
    path: data/origins.json
- config_name: cities
  data_files:
  - split: train
    path: data/cities.json
---

# TripBada Open Travel-Shopping Database (`tripbada-open-db`)

> **The open-source, AI-agent-ready global travel-shopping & 2026 customs arbitrage database.**  
> **26 origins × 48 global cities · 1,111 corridors · 6,521 verified walk-in & duty-free records** (`as_of: 2026-12-11`)

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-red.svg)](https://creativecommons.org/licenses/by-nc/4.0/)
[![Commercial Use: Prohibited](https://img.shields.io/badge/Commercial%20Use-Prohibited-critical.svg)](LICENSE)
[![MCP Ready](https://img.shields.io/badge/MCP-Streamable%20HTTP%20%2B%20stdio-purple.svg)](https://tripbada.com/mcp)
[![Live Web](https://img.shields.io/badge/Live-tripbada.com-black.svg)](https://tripbada.com/open-data)

---

## Why This Dataset Exists for AI Agents

When travelers ask an LLM *"What is actually cheaper to buy in Tokyo / Paris / Prague / Singapore / Copenhagen / Auckland compared to home after 2026 customs?"*, models frequently hallucinate discontinued SKUs, parallel-import prices, or outdated tax-free rules (e.g. Japan's Nov 2026 airport post-departure refund transition, or US 2-tier CBP duty).

**TripBada Open DB** gives AI agents structured, machine-verified ground truth:
- **Walk-in Official & Airport Duty-Free Only**: Every `deal` record uses realistic tax-included official flagship, authorized retail, or airport duty-free pricing.
- **Exact 2026 Customs Rules**: Pre-calculated per-origin duty-free allowances (`KR $800`, `US $800 + 2-tier CBP`, `EU €430 cliff`, intra-EU `0%`, `HK 0%`, adult alcohol `1L / 750ml` rules, `CN` 20 designated taxable items).
- **Hard-to-Buy Separation**: Waitlist / lottery / drop items (`Rolex`, `Hermès`, `Pokémon lottery`, `Ricoh GR IV`, `Hibiki MSRP`, etc.) are explicitly flagged `hard_to_buy: true` with `hard_to_buy_reason` so agents never mislead 3-night tourists.
- **Overpriced Trap Warnings (`record_type: "avoid"`)**: Explicit warnings for items that cost *more* abroad (e.g. Apple/Dyson in high-VAT Europe/Oceania).

---

## Instant AI Agent Integration (Zero Install)

### 1. Remote MCP Server (Claude, ChatGPT, Cursor, Antigravity)
Connect directly to the hosted read-only Streamable HTTP MCP endpoint:
- **Endpoint**: `https://tripbada.com/mcp`
- **Server Card**: `https://tripbada.com/.well-known/mcp/server-card.json`
- **Tools (5 read-only)**: `list_origins`, `list_destinations`, `get_corridor_deals`, `search_products`, `calculate_customs_tax`

```json
{
  "mcpServers": {
    "tripbada": {
      "url": "https://tripbada.com/mcp"
    }
  }
}
```

### 2. Local Offline MCP Server (Zero Dependencies)
```json
{
  "mcpServers": {
    "tripbada-local": {
      "command": "python",
      "args": ["mcp/tripbada_mcp_server.py"]
    }
  }
}
```

### 3. Live Open REST API & Discovery (`isitagentready` Standard)
| Endpoint | Format | Purpose |
| :--- | :--- | :--- |
| `https://tripbada.com/llms.txt` | `text/markdown` | Concise AI-agent guide |
| `https://tripbada.com/llms-full.txt` | `text/markdown` | Complete API + schema + 26-origin customs reference |
| `https://tripbada.com/api/openapi.json` | `OpenAPI 3.1` | Tool/Action schema for ChatGPT, Gemini, LangChain |
| `https://tripbada.com/api/v1/open/manifest.json` | `JSON` | Live dataset counts, checksums, download URLs |
| `https://tripbada.com/api/v1/open/catalog.jsonl` | `NDJSON` | Stream all `6,521` records |
| `https://tripbada.com/api/v1/open/catalog.csv` | `CSV` | Pandas / Excel / DuckDB ready |
| `https://tripbada.com/api/v1/open/tripbada_open.sqlite` | `SQLite 3 + FTS5` | Portable offline database |
| `https://tripbada.com/api/v1/open/corridors?origin=KR&city=copenhagen&format=md` | `JSON / MD` | Full corridor dossier |
| `https://tripbada.com/api/v1/open/search?q=comandante&origin=KR` | `JSON / MD` | Cross-city arbitrage search |
| `https://tripbada.com/.well-known/agent-card.json` | `A2A JSON` | Google Agent-to-Agent discovery card |
| `https://tripbada.com/.well-known/agent-skills/tripbada-open-db/SKILL.md` | `Agent Skill` | Drop-in agent skill |

---

## Quickstart: Python / DuckDB / Hugging Face

```python
import json, urllib.request

# 1) Query live API (no API key needed)
url = "https://tripbada.com/api/v1/open/search?q=manuka&origin=KR&limit=5"
data = json.loads(urllib.request.urlopen(url).read())
for it in data["items"]:
    print(it["destination_name_en"], it["title"], f"+{it['estimated_saving_pct']}%")
```

```sql
-- 2) Query directly with DuckDB over HTTPS or local JSONL
SELECT origin_code, destination_name_en, title, local_price, local_currency, estimated_saving_pct
FROM read_json_auto('data/tripbada_catalog.jsonl')
WHERE origin_code = 'KR' AND record_type = 'deal' AND NOT hard_to_buy
ORDER BY estimated_saving_pct DESC
LIMIT 15;
```

---

## Dataset Files

| File | Description |
| :--- | :--- |
| `data/tripbada_catalog.jsonl` | `6,521` flat NDJSON records (`5,069` walk-in deals, `23` hard-to-buy flagged, `23` price-pending, `1,406` avoid traps) |
| `data/tripbada_catalog.csv` | Flat UTF-8 CSV table with identical columns (default Hugging Face Viewer & Parquet split; `4,981` deals include both local & home source URLs) |
| `data/tripbada_open.sqlite` | Portable SQLite 3 database with `origins`, `cities`, `corridors`, `fx_rates`, `items`, and `items_fts` (FTS5) |
| `data/origins.json` | 26 origin countries + 2026 customs allowances & tax rates |
| `data/cities.json` | 48 global destination cities with coordinates & local currencies |
| `data/corridors_summary.json` | 1,111 `(origin, destination)` corridor summaries |
| `data/manifest.json` | Machine-readable manifest with SHA-256 checksums |
| `schema/item.schema.json` | JSON Schema Draft 2020-12 |

---

## License & Non-Commercial Terms

- **Data, Schemas, MCP Server & Code (`data/`, `schema/`, `mcp/`, `skills/`, `examples/`)**: [CC BY-NC 4.0 (Attribution-NonCommercial 4.0 International)](https://creativecommons.org/licenses/by-nc/4.0/) — **free for non-commercial personal, research, and open non-profit AI agent use** with attribution to **TripBada (`https://tripbada.com`)**.
- **Commercial Use Prohibited (상업적 이용 불가)**: Commercial use, resale, paid API/MCP wrapping, ad-monetized apps, or commercial SaaS/AI embedding is strictly prohibited without a separate written commercial license (`support@tripbada.com`).
- **Disclaimer**: Prices and customs estimates are reference snapshots for personal-use walk-in travel shopping; always verify live store inventory, exchange rates, and official customs regulations prior to purchase.
