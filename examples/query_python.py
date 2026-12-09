"""Example: Query local TripBada SQLite FTS5 DB or live HTTPS API."""
import sqlite3
from pathlib import Path

db = Path(__file__).resolve().parents[1] / "data" / "tripbada_open.sqlite"
with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as conn:
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT destination_name_en, title, local_price, local_currency,
               estimated_net_saving_home_ccy, estimated_saving_pct, canonical_url
        FROM items
        WHERE origin_code = 'KR' AND record_type = 'deal' AND hard_to_buy = 0
        ORDER BY estimated_saving_pct DESC
        LIMIT 10
        """
    ).fetchall()
    for r in rows:
        print(f"[{r['destination_name_en']}] {r['title']} -> {r['local_price']} {r['local_currency']} (save {r['estimated_saving_pct']}%) | {r['canonical_url']}")
