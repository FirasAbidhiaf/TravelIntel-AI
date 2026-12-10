-- TravelIntel AI database initialization (V3)

CREATE TABLE IF NOT EXISTS offers (
    supplier_id VARCHAR(100) NOT NULL DEFAULT 'legacy',
    offer_id VARCHAR(50) NOT NULL,
    provider VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    data_gb DOUBLE PRECISION NOT NULL CHECK (data_gb > 0),
    validity_days INTEGER NOT NULL CHECK (validity_days > 0),
    price_eur NUMERIC(10, 2) NOT NULL CHECK (price_eur > 0),

    PRIMARY KEY (supplier_id, offer_id)
);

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

CREATE TABLE IF NOT EXISTS workflow_errors (
    id BIGSERIAL PRIMARY KEY,
    workflow_name TEXT NOT NULL,
    error_message TEXT NOT NULL,
    error_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);