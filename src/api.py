import os
import hmac

from decimal import Decimal
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Header
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.logger import logger
from src.database import engine
from src.pipeline import run_pipeline
from src.import_offers import import_offers
from src.recommender import recommend_offers
from src.storage.database_loader import DatabaseLoader
from src.collect_suppliers import run_multi_supplier_pipeline


# 1. FASTAPI APPLICATION

app = FastAPI(
    title="TravelIntel AI API",
    description="API for managing validated eSIM offers.",
    version="1.2.0",
)


# 2. PYDANTIC MODELS

class Offer(BaseModel):
    supplier_id: str = "legacy"
    offer_id: str
    provider: str
    country: str
    data_gb: float
    validity_days: int
    price_eur: Decimal


class SupplierOffer(BaseModel):
    offer_id: str = Field(min_length=1)
    provider: str = Field(min_length=1)
    country: str = Field(min_length=1)
    data_gb: float = Field(gt=0, allow_inf_nan=False)
    validity_days: int = Field(gt=0, strict=True)
    price_eur: Decimal = Field(gt=0, allow_inf_nan=False)


# 3. AUTHENTICATION

def verify_import_api_key(api_key: str | None):

    expected_key = os.getenv("IMPORT_API_KEY")

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Import API key is not configured.",
        )

    if not api_key or not hmac.compare_digest(
        api_key, expected_key
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid API key.",
        )


# 4. HEALTH CHECK

@app.get("/health")
def health_check():
    return {"status": "ok"}


# 5. GET ALL OFFERS

@app.get("/offers", response_model=list[Offer])
def get_offers(
    country: str | None = Query(default=None, min_length=1)
):

    sql = """
        SELECT
            supplier_id,
            offer_id,
            provider,
            country,
            data_gb,
            validity_days,
            price_eur
        FROM offers
    """

    parameters = {}

    if country is not None:
        sql += " WHERE LOWER(country) = LOWER(:country)"
        parameters["country"] = country.strip()

    sql += " ORDER BY supplier_id, offer_id"

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text(sql),
                parameters,
            )

            return [
                Offer(**dict(row))
                for row in result.mappings().all()
            ]

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=503,
            detail="Database is currently unavailable.",
        ) from error


# 6. RECOMMEND OFFERS

@app.get("/offers/recommend")
def get_recommendations(
    country: str = Query(min_length=1),
    min_data_gb: float = Query(gt=0),
    trip_days: int = Query(gt=0),
    max_budget: Decimal = Query(gt=0),
):

    try:
        with engine.connect() as connection:

            rows = connection.execute(
                text("""
                    SELECT
                        supplier_id,
                        offer_id,
                        provider,
                        country,
                        data_gb,
                        validity_days,
                        price_eur
                    FROM offers
                """)
            ).mappings().all()

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=503,
            detail="Database is currently unavailable.",
        ) from error

    offers = [dict(row) for row in rows]

    recommendations = recommend_offers(
        offers=offers,
        country=country,
        min_data_gb=min_data_gb,
        trip_days=trip_days,
        max_budget=max_budget,
    )

    return {
        "country": country,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
    }


# 7. GET OFFER BY ID

@app.get("/offers/{offer_id}", response_model=Offer)
def get_offer_by_id(
    offer_id: str,
    supplier_id: str | None = Query(default=None),
):

    sql = """
        SELECT
            supplier_id,
            offer_id,
            provider,
            country,
            data_gb,
            validity_days,
            price_eur
        FROM offers
        WHERE offer_id = :offer_id
    """

    parameters = {"offer_id": offer_id}

    if supplier_id is not None:
        sql += " AND supplier_id = :supplier_id"
        parameters["supplier_id"] = supplier_id.strip().lower()

    try:
        with engine.connect() as connection:

            rows = connection.execute(
                text(sql),
                parameters,
            ).mappings().all()

            if not rows:

                raise HTTPException(
                    status_code=404,
                    detail="Offer not found.",
                )

            if len(rows) > 1:

                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Multiple suppliers have this offer ID. "
                        "Please specify supplier_id."
                    ),
                )

            return Offer(**dict(rows[0]))

    except SQLAlchemyError as error:

        raise HTTPException(
            status_code=503,
            detail="Database is currently unavailable.",
        ) from error


# 8. IMPORT EXISTING CSV

@app.post("/imports/supplier")
def trigger_supplier_import(
    x_api_key: Annotated[str | None, Header()] = None,
):

    verify_import_api_key(x_api_key)

    try:

        run_pipeline()
        imported_count = import_offers()

        return {
            "status": "success",
            "imported_offers": imported_count,
        }

    except (OSError, ValueError, SQLAlchemyError) as error:

        raise HTTPException(
            status_code=500,
            detail="Supplier import failed.",
        ) from error


# 9. IMPORT JSON OFFERS

@app.post("/offers/import")
def import_supplier_offers(
    offers: list[SupplierOffer],
    x_api_key: Annotated[str | None, Header()] = None,
):

    verify_import_api_key(x_api_key)

    logger.info(
        "Supplier import started: %s offers received",
        len(offers),
    )

    if not offers:

        raise HTTPException(
            status_code=400,
            detail="At least one offer is required.",
        )

    offer_ids = [offer.offer_id for offer in offers]

    if len(offer_ids) != len(set(offer_ids)):

        raise HTTPException(
            status_code=400,
            detail="Duplicate offer IDs in request.",
        )

    try:

        loader = DatabaseLoader(engine)

        processed_count = loader.load([
            {
                **offer.model_dump(),
                "supplier_id": "legacy",
            }
            for offer in offers
        ])

    except SQLAlchemyError as error:

        logger.exception("Supplier import failed")

        raise HTTPException(
            status_code=503,
            detail="Database import failed.",
        ) from error

    logger.info(
        "Supplier import completed: %s offers processed",
        processed_count,
    )

    return {
        "status": "success",
        "processed_offers": processed_count,
    }


@app.post("/imports/multi-supplier")
def trigger_multi_supplier_import(
    x_api_key: Annotated[str | None, Header()] = None
):
    verify_import_api_key(x_api_key)

    try:
        result = run_multi_supplier_pipeline()

        return result

    except (OSError, ValueError, RuntimeError, SQLAlchemyError) as error:
        logger.exception("Multi-supplier pipeline failed")

        raise HTTPException(
            status_code=500,
            detail="Multi-supplier pipeline failed."
        ) from error