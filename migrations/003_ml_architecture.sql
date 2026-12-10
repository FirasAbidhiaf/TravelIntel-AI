CREATE SCHEMA IF NOT EXISTS simulation;
CREATE SCHEMA IF NOT EXISTS ml;

-- Synthetic observations for model development
CREATE TABLE IF NOT EXISTS simulation.synthetic_history (
    observation_id BIGSERIAL PRIMARY KEY,
    dataset_id VARCHAR(100) NOT NULL,
    supplier_id VARCHAR(100) NOT NULL,
    offer_id VARCHAR(50) NOT NULL,
    provider VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    data_gb DOUBLE PRECISION NOT NULL CHECK (data_gb > 0),
    validity_days INTEGER NOT NULL CHECK (validity_days > 0),
    price_eur NUMERIC(10, 2) NOT NULL CHECK (price_eur > 0),
    observed_at TIMESTAMPTZ NOT NULL,
    is_anomaly BOOLEAN NOT NULL DEFAULT FALSE,
    anomaly_type VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_synthetic_dataset
ON simulation.synthetic_history (dataset_id);

CREATE INDEX IF NOT EXISTS idx_synthetic_history_lookup
ON simulation.synthetic_history (
    supplier_id,
    offer_id,
    observed_at DESC
);

-- Registry for trained ML models
CREATE TABLE IF NOT EXISTS ml.model_registry (
    model_id BIGSERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    dataset_id VARCHAR(100) NOT NULL,
    training_samples INTEGER NOT NULL,
    metrics JSONB NOT NULL DEFAULT '{}'::JSONB,
    artifact_path TEXT NOT NULL,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (model_name, model_version)
);