ALTER TABLE offers
ADD COLUMN supplier_id VARCHAR(100)
NOT NULL DEFAULT 'legacy';

UPDATE offers
SET supplier_id = 'supplier_a'
WHERE offer_id IN (
    'OFF001',
    'OFF002',
    'OFF003',
    'OFF009'
);

ALTER TABLE offers
DROP CONSTRAINT offers_pkey;

ALTER TABLE offers
ADD CONSTRAINT offers_pkey
PRIMARY KEY (supplier_id, offer_id);