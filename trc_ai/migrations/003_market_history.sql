CREATE INDEX workflow_market_latest ON workflow_records
    (upper(payload->>'symbol'), observed_at DESC, source, external_id)
    WHERE area = 'market-prices';
CREATE INDEX workflow_market_series ON workflow_records
    (upper(payload->>'symbol'), source, (payload->>'currency'), (payload->>'unit'),
     (payload->>'quality'), observed_at, external_id)
    WHERE area = 'market-prices';
