#!/usr/bin/env python3
"""TripBada Open Travel-Shopping DB — Standalone Zero-Dependency MCP Server (stdio).

Reads the local `data/tripbada_open.sqlite` (FTS5) directly — works 100% offline with
Python 3.10+ standard library only (zero pip installs required!).

Connect from Claude Desktop, Cursor, Windsurf, or any MCP client:
{
  "mcpServers": {
    "tripbada": {
      "command": "python",
      "args": ["/path/to/tripbada_open_db/mcp/tripbada_mcp_server.py"]
    }
  }
}

Or connect with ZERO local setup to the live hosted Streamable HTTP endpoint:
  https://tripbada.com/mcp
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "tripbada_open.sqlite"
SERVER_INFO = {"name": "tripbada-open-db", "version": "1.0.0"}
PROTOCOL_VERSION = "2025-03-26"

TOOLS = [
    {
        "name": "list_origins",
        "description": "List all 26 supported origin countries with 2026 personal duty-free allowances, customs tax rates, and alcohol limits.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "list_destinations",
        "description": "List all destination cities reachable from a given origin country, ranked by top post-tax walk-in saving.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "2-letter ISO origin country code (e.g. KR, US, JP, FR, GB, SG)."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20},
            },
            "required": ["origin"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "get_corridor_deals",
        "description": "Get verified walk-in official/duty-free deals, avoid traps, and 2026 customs calculations for an (origin, city) travel corridor.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "2-letter ISO origin code (e.g. KR, US, DE, JP)."},
                "city": {"type": "string", "description": "Destination city slug (e.g. tokyo, paris, singapore, prague, copenhagen, auckland)."},
                "category": {"type": "string", "description": "Optional category filter: lux, gear, wear, beauty, home, liquor, food, drug, book."},
                "include_hard_to_buy": {"type": "boolean", "default": False, "description": "Include waitlist/lottery items normally excluded from 3-night tourist picks."},
            },
            "required": ["origin", "city"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "search_products",
        "description": "Full-text search (SQLite FTS5) across 5,000+ global travel-shopping deals by brand, SKU, product name, category, or city.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query (e.g. 'Comandante', 'Manuka', 'Royal Copenhagen', 'Johnnie Walker Blue', 'Montbell')."},
                "origin": {"type": "string", "description": "Optional 2-letter ISO origin filter (e.g. KR, US)."},
                "city": {"type": "string", "description": "Optional destination city slug filter."},
                "category": {"type": "string", "description": "Optional category filter."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 15},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "calculate_customs_tax",
        "description": "Estimate 2026 personal traveler customs duty & VAT for a single purchase returning to an origin country.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "2-letter ISO origin code (e.g. KR, US, JP, DE, GB)."},
                "price": {"type": "number", "description": "Tax-included purchase price in local destination currency."},
                "currency": {"type": "string", "description": "3-letter destination currency code (e.g. JPY, EUR, USD, DKK, CZK, NZD)."},
                "alcohol": {"type": "boolean", "default": False},
                "intra_eu": {"type": "boolean", "default": False, "description": "True if both origin and destination are EU member states."},
            },
            "required": ["origin", "price", "currency"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
]


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def handle_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    with _connect() as conn:
        if name == "list_origins":
            rows = [dict(r) for r in conn.execute("SELECT * FROM origins ORDER BY origin_code")]
            return {"provider": "TripBada", "license": "CC-BY-NC-4.0", "count": len(rows), "origins": rows}

        if name == "list_destinations":
            oc = str(args.get("origin") or "KR").upper()
            lim = max(1, min(50, int(args.get("limit") or 20)))
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM corridors WHERE origin_code = ? ORDER BY top_saving_home_ccy DESC LIMIT ?",
                    (oc, lim),
                )
            ]
            return {"provider": "TripBada", "origin": oc, "count": len(rows), "destinations": rows}

        if name == "get_corridor_deals":
            oc = str(args.get("origin") or "KR").upper()
            city = str(args.get("city") or "").lower()
            cat = str(args.get("category") or "").lower().strip()
            inc_hard = bool(args.get("include_hard_to_buy", False))
            sql = "SELECT * FROM items WHERE origin_code = ? AND destination_city = ?"
            params: List[Any] = [oc, city]
            if cat and cat != "all":
                sql += " AND category = ?"
                params.append(cat)
            rows = [dict(r) for r in conn.execute(sql, params)]
            deals = [r for r in rows if r["record_type"] == "deal" and not r["hard_to_buy"]]
            hard = [r for r in rows if r["record_type"] == "deal" and r["hard_to_buy"]]
            avoids = [r for r in rows if r["record_type"] == "avoid"]
            deals.sort(key=lambda x: -float(x["estimated_net_saving_home_ccy"] or 0))
            return {
                "provider": "TripBada",
                "license": "CC-BY-NC-4.0",
                "canonical_url": f"https://tripbada.com/?from={oc}&city={city}",
                "deals": deals,
                "hard_to_buy": hard if inc_hard else [],
                "avoid": avoids,
            }

        if name == "search_products":
            q = str(args.get("query") or "").strip()
            oc = str(args.get("origin") or "").upper().strip()
            city = str(args.get("city") or "").lower().strip()
            cat = str(args.get("category") or "").lower().strip()
            lim = max(1, min(50, int(args.get("limit") or 15)))
            # Use LIKE fallback for Korean/Unicode substrings + FTS5
            tokens = [t for t in q.split() if t]
            where = ["record_type = 'deal'", "hard_to_buy = 0"]
            params = []
            if oc:
                where.append("origin_code = ?")
                params.append(oc)
            if city:
                where.append("destination_city = ?")
                params.append(city)
            if cat and cat != "all":
                where.append("category = ?")
                params.append(cat)
            for t in tokens:
                where.append("(lower(title) LIKE ? OR lower(sku) LIKE ? OR lower(seller) LIKE ? OR lower(destination_name_ko) LIKE ? OR lower(destination_name_en) LIKE ?)")
                pat = f"%{t.lower()}%"
                params.extend([pat, pat, pat, pat, pat])
            sql = f"SELECT * FROM items WHERE {' AND '.join(where)} ORDER BY estimated_saving_pct DESC LIMIT ?"
            params.append(lim)
            rows = [dict(r) for r in conn.execute(sql, params)]
            return {"provider": "TripBada", "license": "CC-BY-NC-4.0", "query": q, "count": len(rows), "items": rows}

        if name == "calculate_customs_tax":
            oc = str(args.get("origin") or "KR").upper()
            price = float(args.get("price") or 0)
            ccy = str(args.get("currency") or "USD").upper()
            alcohol = bool(args.get("alcohol", False))
            intra_eu = bool(args.get("intra_eu", False))
            o_row = conn.execute("SELECT * FROM origins WHERE origin_code = ?", (oc,)).fetchone()
            if not o_row:
                return {"error": f"Unknown origin: {oc}"}
            o = dict(o_row)
            fx_local = conn.execute("SELECT rate_to_krw FROM fx_rates WHERE currency = ?", (ccy,)).fetchone()
            fx_home = conn.execute("SELECT rate_to_krw FROM fx_rates WHERE currency = ?", (o["currency"],)).fetchone()
            fx_usd = conn.execute("SELECT rate_to_krw FROM fx_rates WHERE currency = 'USD'").fetchone()
            r_loc = float(fx_local["rate_to_krw"]) if fx_local else 1.0
            r_hom = float(fx_home["rate_to_krw"]) if fx_home else 1.0
            r_usd = float(fx_usd["rate_to_krw"]) if fx_usd else 1380.0
            local_in_home = round(price * (r_loc / max(r_hom, 1e-9)), 2)
            usd_to_home = r_usd / max(r_hom, 1e-9)
            allow = float(o["duty_free_allowance"])
            rate = float(o["default_tax_rate"])
            if intra_eu or (oc == "HK" and not alcohol):
                duty = 0.0
            elif alcohol and oc != "BR":
                duty = 0.0 if (oc != "KR" or local_in_home <= 400.0 * usd_to_home) else round((local_in_home - 400.0 * usd_to_home) * 0.30, 2)
            elif oc == "US":
                ex = max(0.0, local_in_home - allow)
                duty = round(min(ex, 1000.0) * 0.03 + max(0.0, ex - 1000.0) * 0.065, 2)
            elif local_in_home <= allow:
                duty = 0.0
            elif o["allowance_mode"] == "cliff":
                duty = round(local_in_home * rate, 2)
            else:
                duty = round((local_in_home - allow) * rate, 2)
            return {
                "origin": oc,
                "home_currency": o["currency"],
                "local_price": price,
                "local_currency": ccy,
                "local_price_in_home_ccy": local_in_home,
                "duty_free_allowance": allow,
                "estimated_customs_tax": duty,
                "total_landed_cost_home_ccy": round(local_in_home + duty, 2),
                "provider": "TripBada",
                "canonical_url": f"https://tripbada.com/?from={oc}",
            }

        raise ValueError(f"Unknown tool: {name}")


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        if method == "notifications/initialized":
            continue

        if method == "initialize":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            }
        elif method == "ping":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {}}
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        elif method == "tools/call":
            try:
                out = handle_tool_call(str(params.get("name") or ""), params.get("arguments") or {})
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}],
                        "isError": True,
                    },
                }
        else:
            resp = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
