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

# Dataset Card for TripBada Open Travel-Shopping DB

## Dataset Summary

**TripBada Open Travel-Shopping DB** is a structured, verified dataset of **6,521 travel-shopping records** covering **26 origin countries** and **48 global destination cities** (**1,111 corridors**) as of `2026-12-11`.

Every record compares a **walk-in official flagship, authorized store, or airport duty-free tax-included local price** against a **realistic home reference price**, paired with **2026 personal-use traveler customs duty/VAT estimates**.

## Key Quality Guardrails
1. **Walk-in Official / Duty-Free Only**: Excludes gray-market, parallel-import, hotel-delivery-only, and discontinued SKUs.
2. **Tax-Included Store Consistency**: Stores tax-included sticker prices (including Japan's Nov 2026 airport post-departure tax-refund regime) so post-tax savings are conservative and honest.
3. **Hard-to-Buy Flagging (`hard_to_buy`)**: Waitlist, VIP-allocation, and lottery items are explicitly marked `hard_to_buy: true` with `hard_to_buy_reason`.
4. **Avoid / Trap Records (`record_type: "avoid"`)**: Explicitly documents overpriced items tourists should avoid buying abroad.

## Splits & Formats
- `data/tripbada_catalog.jsonl` (`6,521` rows)
- `data/tripbada_catalog.csv` (`6,521` rows)
- `data/tripbada_open.sqlite` (normalized relational + FTS5 full-text index)

## Citation
```bibtex
@dataset{tripbada_open_db_2026,
  title     = {TripBada Open Travel-Shopping & Customs Arbitrage Database},
  author    = {TripBada},
  year      = {2026},
  url       = {https://tripbada.com/open-data},
  license   = {CC-BY-NC-4.0}
}
```

> **Non-Commercial Only**: This dataset is licensed under **CC BY-NC 4.0**. Commercial use is strictly prohibited without a separate written license (`support@tripbada.com`).
