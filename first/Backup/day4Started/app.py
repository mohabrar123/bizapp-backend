from flask import Flask, jsonify, make_response, request
from bson import ObjectId
from pymongo import MongoClient
import jwt
import datetime
from functools import wraps
import bcrypt
from pymongo import MongoClient
from bson import ObjectId

client = MongoClient("mongodb://127.0.0.1:27017")
db = client.bizDB # select the database
businesses = db.biz # select the collection

#client = MongoClient("mongodb://127.0.0.1:27017")
db = client.bizapp      # select the database
staff = db.staff        # select the collection name
blacklist = db.blacklist
app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecret'

# businesses = [
#     {
#         "id": 1,
#         "name": "The Anchor",
#         "town": "Portstewart",
#         "rating": 5,
#         "reviews": [{"id": 1, "username": "Test", "comment": "Test", "stars": 5}]
#     },
#     {"id": 2, "name": "Copper", "town": "Coleraine", "rating": 4, "reviews": []},
#     {"id": 3, "name": "Lost & Found", "town": "Coleraine", "rating": 5, "reviews": []}
# ]


# --- THE DECORATOR ---
def jwt_required(func):
    @wraps(func)
    def jwt_required_wrapper(*args, **kwargs):
        token = None

        # 1. Extract token from Headers
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']

        if not token:
            return jsonify({'message': 'Token is missing'}), 401

        # 2. NEW: Check if the token has been blacklisted (cancelled)
        bl_token = blacklist.find_one({"token": token})
        if bl_token is not None:
            return make_response(jsonify({'message': 'Token has been cancelled'}), 401)

        # 3. Verify and Decode the token
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid'}), 401
        except Exception as e:
            return jsonify({'message': 'An unexpected error occurred'}), 401

        return func(*args, **kwargs)

    return jwt_required_wrapper


# --- AUTH ROUTE ---
@app.route('/api/v1.0/login', methods=['GET'])
def login():
    auth = request.authorization

    # 1. Check if Basic Auth credentials exist
    if not auth or not auth.username or not auth.password:
        return make_response(
            jsonify({'message': 'Authentication required'}),
            401,
            {'WWW-Authenticate': 'Basic realm="Login required"'}
        )

    # 2. Search for user in MongoDB
    user = staff.find_one({'username': auth.username})

    if user:
        # 3. Prepare the stored password for Bcrypt
        password_in_db = user["password"]
        if isinstance(password_in_db, str):
            password_in_db = password_in_db.encode('UTF-8')

        # 4. Verify password
        if bcrypt.checkpw(auth.password.encode('UTF-8'), password_in_db):

            # 5. Generate Token with 'admin' claim
            # We use .get("admin", False) so it defaults to False if the field is missing
            token = jwt.encode({
                'user': auth.username,
                'admin': user.get("admin", False),
                'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
            }, app.config['SECRET_KEY'], algorithm="HS256")

            return make_response(jsonify({'token': token}), 200)

        else:
            return make_response(jsonify({'message': 'Bad password'}), 401)

    return make_response(jsonify({'message': 'Bad username'}), 401)
#logout
@app.route('/api/v1.0/logout', methods=["GET"])
@jwt_required
def logout():
    # Looks for 'x-access-token' in the Postman Headers tab
    token = request.headers.get('x-access-token')

    if token:
        # Save the token to the blacklist collection
        blacklist.insert_one({
            "token": token,
            "logout_time": datetime.datetime.utcnow()
        })
        return make_response(jsonify({'message': 'Logout successful'}), 200)

    return make_response(jsonify({'message': 'Token missing from header'}), 400)

#Checking Admin has only certain permissions
def admin_required(func):
    @wraps(func)
    def admin_required_wrapper(*args, **kwargs):
        # We assume jwt_required has already run, so the token exists
        token = request.headers.get('x-access-token')

        try:
            # Decode to read the 'admin' claim
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])

            # Check if the admin flag is True
            if data.get("admin") is True:
                return func(*args, **kwargs)
            else:
                return make_response(jsonify({'message': 'Admin access required'}), 401)

        except Exception as e:
            # This is a fallback in case jwt_required wasn't called first
            return make_response(jsonify({'message': 'Token validation failed'}), 401)

    return admin_required_wrapper

# --- BUSINESS ROUTES ---

@app.route("/api/v1.0/businesses", methods=["GET"])
def show_all_businesses():
    return make_response(jsonify(businesses), 200)


@app.route("/api/v1.0/businesses/<int:id>", methods=["GET"])
def show_one_business(id):  # Removed @jwt_required: Public access
    data_to_return =[]
    business = next((b for b in businesses if b["id"] == id), None)
    if business:
        data_to_return.append(business)
        return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)


@app.route("/api/v1.0/businesses", methods=["POST"])
@jwt_required  # Added: Token required
def add_business():
    next_id = businesses[-1]["id"] + 1 if businesses else 1
    new_business = {
        "id": next_id,
        "name": request.form.get("name"),
        "town": request.form.get("town"),
        "rating": request.form.get("rating"),
        "reviews": []
    }
    # ADD THIS LINE:
    new_business["url"] = f"http://127.0.0.1:5000/api/v1.0/businesses/{next_id}"
    businesses.append(new_business)
    return make_response(jsonify(new_business), 201)


@app.route("/api/v1.0/businesses/<int:id>", methods=["PUT"])
@jwt_required  # Added: Token required
def edit_business(id):
    business = next((b for b in businesses if b["id"] == id), None)
    if business:
        business["name"] = request.form.get("name", business["name"])
        business["town"] = request.form.get("town", business["town"])
        business["rating"] = request.form.get("rating", business["rating"])
        return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)


@app.route("/api/v1.0/businesses/<int:id>", methods=["DELETE"])
@jwt_required  # Added: Token required
@admin_required     # Step 2: If valid, is the user an admin?
def delete_business(id):
    global businesses
    businesses = [b for b in businesses if b["id"] != id]
    return make_response(jsonify({"result": "Success"}), 200)


# --- REVIEW ROUTES ---

@app.route("/api/v1.0/businesses/<int:id>/reviews", methods=["GET"])
def fetch_all_reviews(id):  # No decorator: Public access
    for business in businesses:
        if business["id"] == id:
            return make_response(jsonify(business["reviews"]), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)


@app.route("/api/v1.0/businesses/<int:b_id>/reviews", methods=["POST"])
@jwt_required  # Added: Token required
def add_new_review(b_id):
    for business in businesses:
        if business["id"] == b_id:
            new_review_id = business["reviews"][-1]["id"] + 1 if business["reviews"] else 1
            new_review = {
                "id": new_review_id,
                "username": request.form.get("username"),
                "comment": request.form.get("comment"),
                "stars": request.form.get("stars")
            }
            business["reviews"].append(new_review)
            return make_response(jsonify(new_review), 201)
    return make_response(jsonify({"error": "Business not found"}), 404)


@app.route("/api/v1.0/businesses/<int:b_id>/reviews/<int:r_id>", methods=["PUT"])
@jwt_required  # Added: Token required
def edit_review(b_id, r_id):
    for business in businesses:
        if business["id"] == b_id:
            for review in business["reviews"]:
                if review["id"] == r_id:
                    review["username"] = request.form.get("username", review["username"])
                    review["comment"] = request.form.get("comment", review["comment"])
                    review["stars"] = request.form.get("stars", review["stars"])
                    return make_response(jsonify(review), 200)
    return make_response(jsonify({"error": "Review not found"}), 404)


@app.route("/api/v1.0/businesses/<int:b_id>/reviews/<int:r_id>", methods=["DELETE"])
@jwt_required  # Added: Token required
@admin_required
def delete_review(b_id, r_id):
    for business in businesses:
        if business["id"] == b_id:
            for review in business["reviews"]:
                if review["id"] == r_id:
                    business["reviews"].remove(review)
                    return make_response(jsonify({"message": "Review deleted"}), 200)
    return make_response(jsonify({"error": "Not found"}), 404)


if __name__ == "__main__":
    app.run(debug=True)