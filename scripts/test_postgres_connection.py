from sqlalchemy import text
from app.db.session import engine

if engine.dialect.name != "postgresql":
    raise RuntimeError("This test requires PostgreSQL.")

with engine.connect() as connection:
    transaction = connection.begin()

    try:
        result = connection.execute(
            text("""
                INSERT INTO equipment_models
                    (manufacturer, model_name, created_at)
                VALUES
                    (:manufacturer, :model_name, NOW())
                RETURNING id
            """),
            {
                "manufacturer": "FaultPath Test",
                "model_name": "PostgreSQL Integration Test",
            },
        )

        model_id = result.scalar_one()

        saved_model = connection.execute(
            text("""
                SELECT manufacturer, model_name
                FROM equipment_models
                WHERE id = :model_id
            """),
            {"model_id": model_id},
        ).one()

        print("PostgreSQL write/read successful:", saved_model)

    finally:
        transaction.rollback()
        print("Test transaction rolled back.")