from pymongo import MongoClient
import json
from pathlib import Path
from bson import ObjectId


# --- Setup Database Connection ---
def get_db():
    client = MongoClient("mongodb://127.0.0.1:27017")
    return client.yelpDB


def create_database():
    db = get_db()

    # Define exact paths for your environment
    business_file = r'E:\Ulster\ConsultancyProject_Internship\BootCampDay1\first\venv\yelp_academic_dataset_business.json'
    user_file = r'E:\Ulster\ConsultancyProject_Internship\BootCampDay1\first\venv\yelp_academic_dataset_user.json'

    # 1. Load Businesses
    print("Starting Business load...")
    businesses = db.businesses
    try:
        with open(business_file, 'r', encoding='utf-8') as f:
            for line in f:
                businesses.insert_one(json.loads(line))
        print("Businesses loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Could not find {business_file}. Please check the filename.")

    # 2. Load Users
    print("Starting User load...")
    users = db.users
    try:
        with open(user_file, 'r', encoding='utf-8') as f:
            for line in f:
                users.insert_one(json.loads(line))
        print("Users loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Could not find {user_file}. Please check the filename.")


def add_reviews_to_businesses():
    db = get_db()
    businesses = db.businesses
    reviews = db.reviews
    num_processed = 0
    for business in businesses.find({}, {"business_id": 1}, no_cursor_timeout=True):
        reviews_of_business = list(reviews.find({"business_id": business["business_id"]}))
        businesses.update_one(
            {"business_id": business["business_id"]},
            {"$set": {
                "reviews": reviews_of_business,
                "review_count": len(reviews_of_business)
            }}
        )
        num_processed += 1
        if num_processed % 1000 == 0:
            print(f"{num_processed} businesses processed")


def add_photos_to_businesses():
    db = get_db()
    businesses = db.businesses
    photos = db.photos
    for business in businesses.find({}, {"business_id": 1}, no_cursor_timeout=True):
        photos_of_business = []
        for photo in photos.find({"business_id": business["business_id"]}):
            photo_obj = {
                "filename": photo["photo_id"] + ".jpg",
                "caption": photo["caption"],
                "label": photo["label"]
            }
            photos_of_business.append(photo_obj)
        businesses.update_one(
            {"business_id": business["business_id"]},
            {"$set": {"photos": photos_of_business, "num_photos": len(photos_of_business)}}
        )


def add_checkins_to_businesses():
    db = get_db()
    businesses = db.businesses
    checkins = db.checkins
    for business in businesses.find({}, {"business_id": 1}, no_cursor_timeout=True):
        for checkin in checkins.find({"business_id": business["business_id"]}):
            dates = [c_i.strip() for c_i in checkin["date"].split(',')]
            businesses.update_one(
                {"business_id": business["business_id"]},
                {"$set": {"checkins": dates, "checkin_count": len(dates)}}
            )


def add_tips_to_businesses():
    db = get_db()
    businesses = db.businesses
    tips = db.tips
    for business in businesses.find({}, {"business_id": 1}, no_cursor_timeout=True):
        tips_of_business = list(tips.find({"business_id": business["business_id"]}))
        businesses.update_one(
            {"business_id": business["business_id"]},
            {"$set": {"tips": tips_of_business, "tip_count": len(tips_of_business)}}
        )


def drop_unwanted_collections():
    db = get_db()
    db.reviews.drop()
    db.photos.drop()
    db.checkins.drop()
    db.tips.drop()


def fetch_required_photos():
    db = get_db()
    businesses = db.businesses
    for business in businesses.find({}, {"photos": 1}, no_cursor_timeout=True):
        for photo in business.get("photos", []):
            src = Path("../yelp_photos/photos/" + photo["filename"])
            dest = Path("./photos/" + photo["filename"])
            if src.exists():
                src.rename(dest)


def purge_inactive_users():
    db = get_db()
    businesses = db.businesses
    users = db.users

    # 1. Get the set of active users
    active_users = set()
    for business in businesses.find({}, {"reviews": 1, "tips": 1}, no_cursor_timeout=True):
        for review in business.get("reviews", []):
            active_users.add(review["user_id"])
        for tip in business.get("tips", []):
            active_users.add(tip["user_id"])

    # 2. Re-import only active users
    users.drop()
    with open('yelp_academic_dataset_users.json') as f:  # Fixed filename
        for line in f:
            this_user = json.loads(line)
            if this_user["user_id"] in active_users:
                users.insert_one(this_user)

    # 3. Clean friends lists
    for user in users.find({}, {"user_id": 1, "friends": 1}):
        friends_list = [f.strip() for f in user["friends"].split(',')]
        active_friends = [f for f in friends_list if f in active_users]
        db.users.update_one(
            {"user_id": user["user_id"]},
            {"$set": {"friends": active_friends}}
        )


def make_locations_GeoJSON():
    db = get_db()
    businesses = db.businesses
    for business in businesses.find({}, {"business_id": 1, "latitude": 1, "longitude": 1}, no_cursor_timeout=True):
        geo_point = {"type": "Point", "coordinates": [business["longitude"], business["latitude"]]}
        businesses.update_one(
            {"business_id": business["business_id"]},
            [
                {"$set": {"location": geo_point}},
                {"$unset": ["longitude", "latitude"]}
            ]
        )


def fix_user_ids_in_businesses():
    db = get_db()
    businesses = db.businesses
    users = db.users
    for business in businesses.find({}, {"reviews": 1, "tips": 1}):
        # Update Reviews
        for review in business.get("reviews", []):
            user_doc = users.find_one({"user_id": review["user_id"]}, {"_id": 1})
            if user_doc:
                review["user_id"] = str(user_doc["_id"])
            if "review_id" in review: del review["review_id"]
            if "business_id" in review: del review["business_id"]

        # Update Tips
        for tip in business.get("tips", []):
            user_doc = users.find_one({"user_id": tip["user_id"]}, {"_id": 1})
            if user_doc:
                tip["user_id"] = str(user_doc["_id"])
            if "business_id" in tip: del tip["business_id"]

        businesses.update_one(
            {"_id": business["_id"]},
            {"$set": {"reviews": business["reviews"], "tips": business["tips"]}}
        )


def fix_user_ids_in_users():
    db = get_db()
    users = db.users
    # Create mapping dictionary
    users_dict = {u["user_id"]: str(u["_id"]) for u in users.find({}, {"_id": 1, "user_id": 1})}

    for user in users.find({}, {"_id": 1, "friends": 1}):
        new_friends = [users_dict[f] for f in user["friends"] if f in users_dict]
        users.update_one(
            {"_id": user["_id"]},
            {"$set": {"friends": new_friends}}
        )


# --- Execution ---
if __name__ == "__main__":
    create_database()
    # add_reviews_to_businesses()
    # add_photos_to_businesses()  # Fixed name
    # add_checkins_to_businesses()
    # add_tips_to_businesses()
    # # drop_unwanted_collections() # Careful: enables other steps to fail if run too early
    # purge_inactive_users()
    # make_locations_GeoJSON()
    # fix_user_ids_in_businesses()
    # fix_user_ids_in_users()