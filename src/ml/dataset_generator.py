import random

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import text, bindparam, Numeric

from ..database import engine


COUNTRY_FACTORS = {
    "France": 1.0,
    "Germany": 1.1,
    "Italy": 0.9,
    "Spain": 0.85,
    "Japan": 1.4,
    "Canada": 1.3,
    "Tunisia": 0.65,
    "Thailand": 0.75,
    "United States": 1.5,
    "United Kingdom": 1.2,
}

SUPPLIERS = {
    "sim_supplier_a": 1.0,
    "sim_supplier_b": 0.9,
    "sim_supplier_c": 1.15,
}

DATA_OPTIONS = [1, 3, 5, 10, 15, 20, 30, 50]

VALIDITY_OPTIONS = [7, 15, 30]


def generate_dataset(
    number_of_offers=200,
    number_of_days=50,
    anomaly_rate=0.05,
    seed=42,
):
    rng = random.Random(seed)

    dataset_id = f"synthetic_{uuid4().hex[:12]}"

    records = []

    start_date = datetime.now(timezone.utc) - timedelta(
        days=number_of_days
    )

    for index in range(number_of_offers):

        supplier = rng.choice(list(SUPPLIERS))
        country = rng.choice(list(COUNTRY_FACTORS))

        data_gb = rng.choice(DATA_OPTIONS)
        validity_days = rng.choice(VALIDITY_OPTIONS)

        offer_id = f"SIM{index + 1:04d}"

        # Simulated reference price
        base_price = (
            (2.5 + data_gb * 0.85 + validity_days * 0.12)
            * COUNTRY_FACTORS[country]
            * SUPPLIERS[supplier]
            * rng.uniform(0.85, 1.15)
        )

        for day in range(number_of_days):

            observed_at = start_date + timedelta(days=day)

            # Normal daily price fluctuations
            price = base_price * rng.uniform(0.9, 1.1)

            is_anomaly = rng.random() < anomaly_rate

            anomaly_type = None

            if is_anomaly:

                anomaly_type = rng.choice([
                    "price_spike",
                    "price_drop",
                ])

                if anomaly_type == "price_spike":
                    price *= rng.uniform(3.0, 7.0)

                else:
                    price *= rng.uniform(0.05, 0.2)

            price = max(0.01, round(price, 2))

            records.append({
                "dataset_id": dataset_id,
                "supplier_id": supplier,
                "offer_id": offer_id,
                "provider": supplier,
                "country": country,
                "data_gb": data_gb,
                "validity_days": validity_days,
                "price_eur": Decimal(str(price)),
                "observed_at": observed_at,
                "is_anomaly": is_anomaly,
                "anomaly_type": anomaly_type,
            })

    return dataset_id, records


def save_dataset(records):

    statement = text("""
        INSERT INTO simulation.synthetic_history (
            dataset_id,
            supplier_id,
            offer_id,
            provider,
            country,
            data_gb,
            validity_days,
            price_eur,
            observed_at,
            is_anomaly,
            anomaly_type
        )
        VALUES (
            :dataset_id,
            :supplier_id,
            :offer_id,
            :provider,
            :country,
            :data_gb,
            :validity_days,
            :price_eur,
            :observed_at,
            :is_anomaly,
            :anomaly_type
        )
    """).bindparams(
        bindparam("price_eur", type_=Numeric(10, 2))
    )

    with engine.begin() as connection:

        connection.execute(statement, records)

    return len(records)


def main():

    dataset_id, records = generate_dataset()

    inserted = save_dataset(records)

    anomalies = sum(
        record["is_anomaly"] for record in records
    )

    print("\nSynthetic dataset generated successfully")
    print(f"Dataset ID: {dataset_id}")
    print(f"Total observations: {inserted}")
    print(f"Normal observations: {inserted - anomalies}")
    print(f"Anomalies: {anomalies}")
    print(f"Anomaly rate: {anomalies / inserted:.2%}")
    print("Storage: simulation.synthetic_history")


if __name__ == "__main__":
    main()