from pathlib import Path
from sqlalchemy import text
from src.database import engine

MIGRATION_FILE = Path(__file__).with_name(
    "001_supplier_identity.sql"
)


def migrate():

    sql = MIGRATION_FILE.read_text(encoding="utf-8")

    with engine.begin() as connection:

        connection.execute(text(
            "LOCK TABLE offers IN ACCESS EXCLUSIVE MODE"
        ))

        connection.execute(text("""
            CREATE TABLE offers_backup_001
            AS TABLE offers
        """))

        statements = [
            statement.strip()
            for statement in sql.split(";")
            if statement.strip()
        ]

        for statement in statements:
            connection.execute(text(statement))

        count = connection.execute(
            text("SELECT COUNT(*) FROM offers")
        ).scalar()

    print("Migration completed successfully!")
    print(f"Existing offers preserved: {count}")


if __name__ == "__main__":
    migrate()