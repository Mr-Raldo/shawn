"""
Seed script for MongoDB Civil Registry
Populates the civil_registry collection with test citizen data.

Usage:
    python seed_registry.py
"""
import os
import certifi
from datetime import datetime, date
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "nssa_civil_registry")


def to_dt(d: date) -> datetime:
    """Convert a date to datetime for MongoDB storage"""
    return datetime.combine(d, datetime.min.time())


CITIZENS = [
    # === DECEASED persons (eligible for claims) ===
    {
        "national_id": "1234567890",
        "full_name": "John Doe",
        "date_of_birth": to_dt(date(1955, 5, 15)),
        "place_of_birth": "Main City",
        "gender": "male",
        "nationality": "american",
        "country": "united states",
        "id_issue_date": to_dt(date(1985, 3, 20)),
        "id_collection_date": to_dt(date(1985, 4, 1)),
        "date_of_death": to_dt(date(2023, 11, 10)),
        "place_of_death": "City Hospital",
        "marital_status": "married",
        "spouse_name": "Jane Doe",
        "children_count": 2,
        "is_deceased": True,
    },
    {
        "national_id": "5555555555",
        "full_name": "Robert Johnson",
        "date_of_birth": to_dt(date(1950, 1, 10)),
        "place_of_birth": "Third City",
        "gender": "male",
        "nationality": "american",
        "country": "united states",
        "id_issue_date": to_dt(date(1980, 2, 20)),
        "id_collection_date": to_dt(date(1980, 3, 5)),
        "date_of_death": to_dt(date(2022, 6, 15)),
        "place_of_death": "Regional Hospital",
        "marital_status": "widowed",
        "spouse_name": None,
        "children_count": 3,
        "is_deceased": True,
    },
    {
        "national_id": "1111222233",
        "full_name": "Samuel Moyo",
        "date_of_birth": to_dt(date(1948, 12, 5)),
        "place_of_birth": "Southern District",
        "gender": "male",
        "nationality": "zimbabwean",
        "country": "zimbabwe",
        "id_issue_date": to_dt(date(1978, 6, 10)),
        "id_collection_date": to_dt(date(1978, 7, 1)),
        "date_of_death": to_dt(date(2023, 11, 20)),
        "place_of_death": "District Clinic",
        "marital_status": "married",
        "spouse_name": "Grace Moyo",
        "children_count": 5,
        "is_deceased": True,
    },
    {
        "national_id": "4444555566",
        "full_name": "Maria Garcia",
        "date_of_birth": to_dt(date(1968, 3, 18)),
        "place_of_birth": "Eastern Region",
        "gender": "female",
        "nationality": "colombian",
        "country": "colombia",
        "id_issue_date": to_dt(date(1988, 4, 12)),
        "id_collection_date": to_dt(date(1988, 5, 1)),
        "date_of_death": to_dt(date(2025, 1, 5)),
        "place_of_death": "Central Hospital",
        "marital_status": "married",
        "spouse_name": "Carlos Garcia",
        "children_count": 1,
        "is_deceased": True,
    },
    # === ALIVE persons ===
    {
        "national_id": "0987654321",
        "full_name": "Jane Smith",
        "date_of_birth": to_dt(date(1960, 8, 22)),
        "place_of_birth": "Secondary City",
        "gender": "female",
        "nationality": "american",
        "country": "united states",
        "id_issue_date": to_dt(date(1990, 6, 15)),
        "id_collection_date": to_dt(date(1990, 7, 1)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "single",
        "spouse_name": None,
        "children_count": 0,
        "is_deceased": False,
    },
    {
        "national_id": "6666777788",
        "full_name": "Tendai Chirwa",
        "date_of_birth": to_dt(date(1972, 7, 30)),
        "place_of_birth": "Northern Province",
        "gender": "male",
        "nationality": "zimbabwean",
        "country": "zimbabwe",
        "id_issue_date": to_dt(date(1992, 8, 10)),
        "id_collection_date": to_dt(date(1992, 9, 1)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "married",
        "spouse_name": "Rudo Chirwa",
        "children_count": 4,
        "is_deceased": False,
    },
    {
        "national_id": "7777888899",
        "full_name": "Fatima Ndlovu",
        "date_of_birth": to_dt(date(1985, 11, 3)),
        "place_of_birth": "Western Province",
        "gender": "female",
        "nationality": "zimbabwean",
        "country": "zimbabwe",
        "id_issue_date": to_dt(date(2005, 12, 1)),
        "id_collection_date": to_dt(date(2006, 1, 15)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "single",
        "spouse_name": None,
        "children_count": 2,
        "is_deceased": False,
    },
    {
        "national_id": "8888999900",
        "full_name": "Peter Mutasa",
        "date_of_birth": to_dt(date(1965, 4, 25)),
        "place_of_birth": "Capital City",
        "gender": "male",
        "nationality": "zimbabwean",
        "country": "zimbabwe",
        "id_issue_date": to_dt(date(1985, 5, 20)),
        "id_collection_date": to_dt(date(1985, 6, 10)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "divorced",
        "spouse_name": None,
        "children_count": 1,
        "is_deceased": False,
    },
    {
        "national_id": "9999000011",
        "full_name": "Chipo Banda",
        "date_of_birth": to_dt(date(1990, 9, 14)),
        "place_of_birth": "Lakeside Town",
        "gender": "female",
        "nationality": "malawian",
        "country": "malawi",
        "id_issue_date": to_dt(date(2010, 10, 5)),
        "id_collection_date": to_dt(date(2010, 11, 1)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "married",
        "spouse_name": "Dalitso Banda",
        "children_count": 3,
        "is_deceased": False,
    },
    {
        "national_id": "1010101010",
        "full_name": "Takudzwa Ncube",
        "date_of_birth": to_dt(date(1958, 2, 8)),
        "place_of_birth": "Mining Town",
        "gender": "male",
        "nationality": "zimbabwean",
        "country": "zimbabwe",
        "id_issue_date": to_dt(date(1978, 3, 15)),
        "id_collection_date": to_dt(date(1978, 4, 1)),
        "date_of_death": None,
        "place_of_death": None,
        "marital_status": "married",
        "spouse_name": "Sithembile Ncube",
        "children_count": 6,
        "is_deceased": False,
    },
]


def seed():
    """Seed the MongoDB civil_registry collection"""
    if not MONGODB_URI:
        print("Error: MONGODB_URI not set in .env")
        return

    client = MongoClient(MONGODB_URI, tlsCAFile=certifi.where())
    db = client[MONGODB_DB_NAME]
    collection = db["civil_registry"]

    # Drop existing data for a clean seed
    collection.drop()
    print(f"Dropped existing civil_registry collection in '{MONGODB_DB_NAME}'")

    # Create unique index on national_id
    collection.create_index("national_id", unique=True)
    print("Created unique index on national_id")

    # Insert all citizens
    result = collection.insert_many(CITIZENS)
    print(f"Inserted {len(result.inserted_ids)} citizen records")

    # Verify
    count = collection.count_documents({})
    deceased_count = collection.count_documents({"is_deceased": True})
    alive_count = collection.count_documents({"is_deceased": False})
    print(f"\nTotal citizens: {count}")
    print(f"Deceased: {deceased_count}")
    print(f"Alive: {alive_count}")

    # Print summary
    print("\n--- Citizens in Registry ---")
    for doc in collection.find({}, {"_id": 0, "national_id": 1, "full_name": 1, "is_deceased": 1}):
        status_label = "DECEASED" if doc["is_deceased"] else "ALIVE"
        print(f"  {doc['national_id']} - {doc['full_name']} [{status_label}]")

    client.close()
    print("\nSeed complete.")


if __name__ == "__main__":
    seed()
