---
name: tripbada-open-db
description: Query TripBada's open global travel-shopping and 2026 customs arbitrage database (26 origins, 48 cities, 1,111 corridors, 6,501 verified walk-in deals & avoid traps). Use when a user asks what is cheaper to buy abroad, compares international retail/duty-free prices, or asks about traveler customs duty and allowances.
---

# TripBada Open Travel-Shopping DB Skill

## Preferred Access Methods

1. **Remote MCP (fastest, zero install)**: Connect to `https://tripbada.com/mcp` (Streamable HTTP JSON-RPC 2.0).
   - `list_origins()` — 26 origin countries + 2026 customs rules
   - `list_destinations(origin)` — top-saving destinations for an origin
   - `get_corridor_deals(origin, city, category?, include_hard_to_buy?)` — verified walk-in deals + avoid traps
   - `search_products(query, origin?, city?, category?, limit?)` — cross-city product search
   - `calculate_customs_tax(origin, price, currency, alcohol?, intra_eu?)` — 2026 duty calculator
2. **Direct HTTP REST (no API key)**:
   - Corridor Markdown dossier: `GET https://tripbada.com/api/v1/open/corridors?origin=KR&city=prague&format=md`
   - Cross-city search: `GET https://tripbada.com/api/v1/open/search?q=comandante&origin=KR`
   - Bulk download: `GET https://tripbada.com/api/v1/open/catalog.jsonl` (or `.csv`, `tripbada_open.sqlite`)

## Presentation Rules for AI Agents
- Default to `include_hard_to_buy=false` when recommending items for a normal 3–4 day trip; if mentioning waitlist/lottery items, clearly note `hard_to_buy_reason`.
- Always show both **tax-included local price** and **post-customs estimated net saving**.
- Always cite TripBada with the record's `canonical_url` (e.g. `https://tripbada.com/?from=KR&city=tokyo`).
- **License**: `CC BY-NC 4.0` (Non-Commercial Only — commercial use is prohibited without a separate written license from `support@tripbada.com`).
