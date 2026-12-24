from datetime import datetime, timezone
from functools import lru_cache

from bson import ObjectId

from database_panel import get_database


@lru_cache(maxsize=1)
def get_owner_info_collection():
    collection = get_database()["owner_info"]
    collection.create_index(
        [("category", 1), ("field", 1)],
        unique=True,
    )
    return collection


def get_owner_facts() -> list[dict[str, str]]:
    facts = get_owner_info_collection().find(
        {},
        projection={"category": 1, "field": 1, "value": 1},
    ).sort([("category", 1), ("field", 1)])
    return [
        {
            "id": str(fact["_id"]),
            "category": fact["category"],
            "field": fact["field"],
            "value": fact["value"],
        }
        for fact in facts
    ]


def add_owner_fact(category: str, field: str, value: str) -> str:
    category, field, value = _validate_fact(category, field, value)
    now = datetime.now(timezone.utc)
    result = get_owner_info_collection().insert_one(
        {
            "category": category,
            "field": field,
            "value": value,
            "created_at": now,
            "updated_at": now,
        }
    )
    return str(result.inserted_id)


def update_owner_fact(
    fact_id: str,
    category: str,
    field: str,
    value: str,
) -> None:
    category, field, value = _validate_fact(category, field, value)
    result = get_owner_info_collection().update_one(
        {"_id": ObjectId(fact_id)},
        {
            "$set": {
                "category": category,
                "field": field,
                "value": value,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    if result.matched_count != 1:
        raise RuntimeError("Could not find the selected profile detail.")


def _validate_fact(category: str, field: str, value: str) -> tuple[str, str, str]:
    category, field, value = category.strip(), field.strip(), value.strip()
    if not category or not field or not value:
        raise ValueError("Category, field, and value are required.")
    return category, field, value