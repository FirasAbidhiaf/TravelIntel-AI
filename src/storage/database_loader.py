from decimal import Decimal

from sqlalchemy import text, bindparam, Numeric

from ..database import engine


class DatabaseLoader:

    def __init__(self, db_engine=engine):
        self.engine = db_engine

    def load(self, offers: list[dict]) -> int:

        if not offers:
            return 0

        # Update current offers
        statement = text("""
            INSERT INTO offers (
                supplier_id,
                offer_id,
                provider,
                country,
                data_gb,
                validity_days,
                price_eur
            )
            VALUES (
                :supplier_id,
                :offer_id,
                :provider,
                :country,
                :data_gb,
                :validity_days,
                :price_eur
            )
            ON CONFLICT (supplier_id, offer_id)
            DO UPDATE SET
                provider = EXCLUDED.provider,
                country = EXCLUDED.country,
                data_gb = EXCLUDED.data_gb,
                validity_days = EXCLUDED.validity_days,
                price_eur = EXCLUDED.price_eur
        """).bindparams(
            bindparam("price_eur", type_=Numeric(10, 2))
        )

        # Store historical observations
        history_statement = text("""
            INSERT INTO offer_history (
                supplier_id,
                offer_id,
                provider,
                country,
                data_gb,
                validity_days,
                price_eur
            )
            VALUES (
                :supplier_id,
                :offer_id,
                :provider,
                :country,
                :data_gb,
                :validity_days,
                :price_eur
            )
        """).bindparams(
            bindparam("price_eur", type_=Numeric(10, 2))
        )

        # Prepare validated records
        records = [
            {
                "supplier_id": offer.get(
                    "supplier_id", "legacy"
                ).strip().lower(),
                "offer_id": str(offer["offer_id"]).strip(),
                "provider": offer["provider"],
                "country": offer["country"],
                "data_gb": float(offer["data_gb"]),
                "validity_days": int(offer["validity_days"]),
                "price_eur": Decimal(str(offer["price_eur"]))
            }
            for offer in offers
        ]

        # Atomic transaction
        with self.engine.begin() as connection:

            connection.execute(statement, records)
            connection.execute(history_statement, records)

        return len(records)