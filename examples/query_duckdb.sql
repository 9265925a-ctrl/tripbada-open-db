-- Top 15 walk-in deals from KR across all 43 destination cities
SELECT
  destination_name_en AS city,
  title,
  local_price,
  local_currency,
  home_price,
  estimated_duty_in_home_ccy AS est_duty,
  estimated_net_saving_home_ccy AS net_saving_krw,
  estimated_saving_pct AS saving_pct,
  canonical_url
FROM read_json_auto('data/tripbada_catalog.jsonl')
WHERE origin_code = 'KR'
  AND record_type = 'deal'
  AND NOT hard_to_buy
ORDER BY estimated_saving_pct DESC
LIMIT 15;
