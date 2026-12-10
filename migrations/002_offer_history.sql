CREATE TABLE IF NOT EXISTS offer_history (
    history_id BIGSERIAL PRIMARY KEY,
    supplier_id VARCHAR(100) NOT NULL,
    offer_id VARCHAR(50) NOT NULL,
    provider VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    data_gb DOUBLE PRECISION NOT NULL,
    validity_days INTEGER NOT NULL,
    price_eur NUMERIC(10, 2) NOT NULL,
    observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_offer_history_lookup
ON offer_history (supplier_id, offer_id, observed_at DESC);