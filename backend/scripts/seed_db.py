
import json
from pathlib import Path
from sqlalchemy.dialects.postgresql import insert
from app.database import SessionLocal
from app.models import Restaurant, Dish


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def seed_db():
    db = SessionLocal()

    try:
        # Load restaurant data
        with open(DATA_DIR / "restaurants.json", encoding="utf-8") as f:
            restaurants = json.load(f)

        # Load dish data
        with open(DATA_DIR / "dishes.json", encoding="utf-8") as f:
            dishes = json.load(f)

        print(f"Restaurants loaded: {len(restaurants)}")
        print(f"Dishes loaded: {len(dishes)}")

        # Insert restaurants first
        db.execute(
            insert(Restaurant)
            .values(restaurants)
            .on_conflict_do_nothing(index_elements=["id"])
        )

        # Insert dishes in batches
        batch_size = 500

        for i in range(0, len(dishes), batch_size):
            batch = dishes[i:i + batch_size]

            db.execute(
                insert(Dish)
                .values(batch)
                .on_conflict_do_nothing(index_elements=["id"])
            )

        # Save changes permanently
       restaurant_count = db.query(Restaurant).count()
dish_count = db.query(Dish).count()

db.commit()

print("Database seeded successfully!")
print("Total restaurants:", restaurant_count)
print("Total dishes:", dish_count)
    except Exception as e:
        db.rollback()
        print("Database seeding failed:")
        print(e)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_db()
