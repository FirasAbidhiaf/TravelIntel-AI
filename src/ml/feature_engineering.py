import pandas as pd

from sqlalchemy import text

from ..database import engine


FEATURE_COLUMNS = [
    "price_eur",
    "data_gb",
    "validity_days",
    "price_per_gb",
    "price_per_day",
    "historical_median_price",
    "price_ratio",
]


def load_dataset(dataset_id=None):

    with engine.connect() as connection:

        if dataset_id is None:

            dataset_id = connection.execute(text("""
                SELECT dataset_id
                FROM simulation.synthetic_history
                ORDER BY observation_id DESC
                LIMIT 1
            """)).scalar()

        if dataset_id is None:
            raise ValueError("No synthetic dataset found.")

        query = text("""
            SELECT
                observation_id,
                dataset_id,
                supplier_id,
                offer_id,
                country,
                data_gb,
                validity_days,
                price_eur,
                observed_at,
                is_anomaly,
                anomaly_type
            FROM simulation.synthetic_history
            WHERE dataset_id = :dataset_id
            ORDER BY observed_at, observation_id
        """)

        dataframe = pd.read_sql(
            query,
            connection,
            params={"dataset_id": dataset_id},
        )

    if dataframe.empty:
        raise ValueError("The selected dataset is empty.")

    return dataframe


def build_features(dataframe):

    df = dataframe.copy()

    df["observed_at"] = pd.to_datetime(
        df["observed_at"], utc=True
    )

    df = df.sort_values([
        "dataset_id",
        "supplier_id",
        "offer_id",
        "observed_at",
        "observation_id",
    ])

    df["price_eur"] = df["price_eur"].astype(float)

    # Basic numerical features
    df["price_per_gb"] = (
        df["price_eur"] / df["data_gb"]
    )

    df["price_per_day"] = (
        df["price_eur"] / df["validity_days"]
    )

    # Historical features using previous observations only
    df["historical_median_price"] = (
        df.groupby([
            "dataset_id",
            "supplier_id",
            "offer_id",
        ])["price_eur"]
        .transform(
            lambda prices: prices.shift(1)
            .rolling(window=7, min_periods=3)
            .median()
        )
    )

    # Remove observations without sufficient history
    df = df.dropna(
        subset=["historical_median_price"]
    ).copy()

    df["price_ratio"] = (
        df["price_eur"]
        / df["historical_median_price"]
    )

    return df.reset_index(drop=True)


def main():

    raw_data = load_dataset()

    features = build_features(raw_data)

    print("\nFeature engineering completed")
    print(f"Dataset: {raw_data['dataset_id'].iloc[0]}")
    print(f"Raw observations: {len(raw_data)}")
    print(f"Usable observations: {len(features)}")
    print(f"Number of ML features: {len(FEATURE_COLUMNS)}")

    print("\nFeature preview:")
    print(
        features[FEATURE_COLUMNS]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()