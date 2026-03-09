from flask import Flask, jsonify, make_response, request
from bson import ObjectId
from pymongo import MongoClient
import jwt
import datetime
from functools import wraps
app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecret'



businesses = [
    {
        "id": 1,
        "name": "The Anchor",
        "town": "Portstewart",
        "rating": 5,
        "reviews": [
            {
                "id": 1,
                "username": "Test",
                "comment": "Test",
                "stars": 5
            }
        ]
    },
    {
        "id": 2,
        "name": "Copper",
        "town": "Coleraine",
        "rating": 4,
        "reviews": []
    },
    {
        "id": 3,
        "name": "Lost & Found",
        "town": "Coleraine",
        "rating": 5,
        "reviews": []
    }
]


# --- THE DECORATOR ---
def jwt_required(func):
    @wraps(func)
    def jwt_required_wrapper(*args, **kwargs):
        # Looks for ?token=YOUR_TOKEN_HERE in the URL
        token = request.args.get('token')

        if not token:
            return jsonify({'message': 'Token is missing'}), 401

        try:
            # Decode using the same Secret Key and Algorithm
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except:
            return jsonify({'message': 'Token is invalid'}), 401

        return func(*args, **kwargs)

    return jwt_required_wrapper
#login
@app.route('/api/v1.0/login', methods=['GET'])
def login():
    auth = request.authorization

    # 1. Check if auth exists and password is correct
    if auth and auth.password == 'password':
        # 2. Generate the Token
        token = jwt.encode({
            'user': auth.username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
        }, app.config['SECRET_KEY'], algorithm="HS256")  # Specify algorithm

        # 3. Return the token (PyJWT 2.0+ returns a string, no need to decode)
        return jsonify({'token': token})

    # 4. If auth fails, return 401 Unauthorized
    return make_response(
        'Could not verify',
        401,
        {'WWW-Authenticate': 'Basic realm="Login required"'}
    )
# --- BUSINESS ROUTES ---

@app.route("/api/v1.0/businesses", methods=["GET"])
def show_all_businesses():
    return make_response(jsonify(businesses), 200)

@app.route("/api/v1.0/businesses/<int:id>", methods=["GET"])
@jwt_required
def show_one_business(id):
    business = next((b for b in businesses if b["id"] == id), None)
    if business:
        return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)

@app.route("/api/v1.0/businesses", methods=["POST"])
def add_business():
    next_id = businesses[-1]["id"] + 1 if businesses else 1
    new_business = {
        "id": next_id,
        "name": request.form.get("name"),
        "town": request.form.get("town"),
        "rating": request.form.get("rating"),
        "reviews": []
    }
    businesses.append(new_business)
    return make_response(jsonify(new_business), 201)

@app.route("/api/v1.0/businesses/<int:id>", methods=["PUT"])
def edit_business(id):
    business = next((b for b in businesses if b["id"] == id), None)
    if business:
        business["name"] = request.form.get("name", business["name"])
        business["town"] = request.form.get("town", business["town"])
        business["rating"] = request.form.get("rating", business["rating"])
        return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)

@app.route("/api/v1.0/businesses/<int:id>", methods=["DELETE"])
def delete_business(id):
    global businesses
    businesses = [b for b in businesses if b["id"] != id]
    return make_response(jsonify({"result": "Success"}), 200)

# --- REVIEW ROUTES ---

# GET all reviews for a specific business
@app.route("/api/v1.0/businesses/<int:id>/reviews", methods=["GET"])
def fetch_all_reviews(id):
    for business in businesses:
        if business["id"] == id:
            return make_response(jsonify(business["reviews"]), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)

# POST a new review to a specific business
# @app.route("/api/v1.0/businesses/<int:b_id>/reviews", methods=["POST"])
# def add_new_review(b_id):
#     for business in businesses:
#         if business["id"] == b_id:
#             # Logic to determine the next review ID
#             if not business["reviews"]:
#                 new_review_id = 1
#             else:
#                 new_review_id = business["reviews"][-1]["id"] + 1
#
#             new_review = {
#                 "id": new_review_id,
#                 "username": request.form.get("username"),
#                 "comment": request.form.get("comment"),
#                 "stars": request.form.get("stars")
#             }
#
#             business["reviews"].append(new_review)
#             return make_response(jsonify(new_review), 201)
#
#     return make_response(jsonify({"error": "Business not found"}), 404)
@app.route("/api/v1.0/businesses/<int:b_id>/reviews",methods=["POST"])
def add_new_review(b_id):
    for business in businesses:
        if business["id"] == b_id:
            if len(business["reviews"]) == 0:
                new_review_id = 1
            else:
                new_review_id = business["reviews"][-1]["id"] + 1
            new_review = {
                "id": new_review_id,
                "username" : request.form["username"],
                "comment" : request.form["comment"],
                "stars" : request.form["stars"]
            }
            business["reviews"].append(new_review)
            break
    return make_response( jsonify( new_review ), 201 )


@app.route("/api/v1.0/businesses/<int:b_id>/reviews/<int:r_id>", methods=["PUT"])
def edit_review(b_id, r_id):
    for business in businesses:
        if business["id"] == b_id:
            for review in business["reviews"]:
                if review["id"] == r_id:
                    # Using .get() prevents 400 errors if a field is missing
                    review["username"] = request.form.get("username", review["username"])
                    review["comment"] = request.form.get("comment", review["comment"])
                    review["stars"] = request.form.get("stars", review["stars"])
                    return make_response(jsonify(review), 200)

    return make_response(jsonify({"error": "Review or Business not found"}), 404)


@app.route("/api/v1.0/businesses/<int:b_id>/reviews/<int:r_id>", methods=["DELETE"])
def delete_review(b_id, r_id):
    for business in businesses:
        if business["id"] == b_id:
            for review in business["reviews"]:
                if review["id"] == r_id:
                    business["reviews"].remove(review)
                    return make_response(jsonify({"message": "Review deleted"}), 200)

            return make_response(jsonify({"error": "Review not found"}), 404)

    return make_response(jsonify({"error": "Business not found"}), 404)

if __name__ == "__main__":
    app.run(debug=True)