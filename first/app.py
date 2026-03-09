from flask import Flask, jsonify, make_response, request
from bson import ObjectId
from pymongo import MongoClient
import jwt
import datetime
from functools import wraps
import bcrypt
from pymongo import MongoClient
from bson import ObjectId
from flask import Flask, jsonify, make_response, request
from flask_cors import CORS # You might need to pip install flask-cors
import pymongo
from bson import ObjectId

app = Flask(__name__)

client = MongoClient("mongodb://127.0.0.1:27017")
db = client.bizDB # select the database
businesses = db.biz # select the collection

#client = MongoClient("mongodb://127.0.0.1:27017")
db = client.bizapp      # select the database
staff = db.staff        # select the collection name
blacklist = db.blacklist
app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecret'
# This configuration is more aggressive:
# It allows the specific Angular port and all common methods
CORS(app, resources={r"/api/*": {"origins": "http://localhost:4200"}})

@app.after_request
def add_header(response):
    response.headers['Access-Control-Allow-Origin'] = 'http://localhost:4200'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,PUT,POST,DELETE,OPTIONS'
    return response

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
    #return make_response(jsonify(businesses), 200)
    # 1. Get arguments with default values (cleaner than multiple if-statements)
    page_num = int(request.args.get('pn', 1))
    page_size = int(request.args.get('ps', 10))
    page_start = (page_size * (page_num - 1))

    data_to_return = []

    # 2. Execute the MongoDB query with Skip and Limit
    cursor = businesses.find().skip(page_start).limit(page_size)

    for business in cursor:
        business['_id'] = str(business['_id'])

        # 3. Safe check: Only loop if reviews exist and contain an '_id'
        for review in business.get('reviews', []):
            if isinstance(review, dict) and '_id' in review:
                review['_id'] = str(review['_id'])

        data_to_return.append(business)

    return make_response(jsonify(data_to_return), 200)
    # MANUALLY ADD THE CORS HEADERS
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "*")
    response.headers.add("Access-Control-Allow-Methods", "*")

    return response


@app.route("/api/v1.0/businesses/<string:id>", methods=["GET"])
def show_one_business(id):  # Removed @jwt_required: Public access
    business = businesses.find_one({'_id': ObjectId(id)})
    if business is not None:
        business['_id'] = str(business['_id'])
    for review in business['reviews']:
        review['_id'] = str(review['_id'])
    return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)


@app.route("/api/v1.0/businesses", methods=["POST"])
# @jwt_required  # Uncomment this when testing with a token
def add_business():
    # 1. Check if the required fields are in the POST form
    if "name" in request.form and "town" in request.form and "rating" in request.form:

        # 2. Build the document for MongoDB
        # We don't need 'id' anymore because MongoDB creates '_id' automatically
        new_business = {
            "name": request.form.get("name"),
            "town": request.form.get("town"),
            "rating": request.form.get("rating"),
            "reviews": []
        }

        # 3. Insert into the collection and get the new ID
        result = businesses.insert_one(new_business)

        # 4. Create the link to the new business
        new_business_link = "http://localhost:5000/api/v1.0/businesses/" + str(result.inserted_id)

        # 5. Return success (Status 201: Created)
        return make_response(jsonify({"url": new_business_link}), 201)

    else:
        # 6. If data is missing, return a Bad Request error (Status 400)
        return make_response(jsonify({"error": "Missing form data"}), 400)


@app.route("/api/v1.0/businesses/<string:id>", methods=["PUT"])
def edit_business(id):
    # 1. Check for required form data
    if "name" in request.form and "town" in request.form and "rating" in request.form:
        try:
            # 2. Attempt the update in MongoDB
            result = businesses.update_one(
                {"_id": ObjectId(id)},
                {"$set": {
                    "name": request.form.get("name"),
                    "town": request.form.get("town"),
                    "rating": request.form.get("rating")
                }}
            )

            # 3. Check if a document was actually found and updated
            if result.matched_count == 1:
                edited_business_link = "http://localhost:5000/api/v1.0/businesses/" + id
                return make_response(jsonify({"url": edited_business_link}), 200)
            else:
                return make_response(jsonify({"error": "Invalid business ID"}), 404)

        except InvalidId:
            return make_response(jsonify({"error": "Invalid ID format"}), 400)
    else:
        # 4. Return 400 if the form is incomplete
        return make_response(jsonify({"error": "Missing form data"}), 400)


@app.route("/api/v1.0/businesses/<string:id>", methods=["DELETE"])
def delete_business(id):
    try:
        # 1. Attempt to delete the document
        result = businesses.delete_one({"_id": ObjectId(id)})

        # 2. Check if a document was actually deleted
        if result.deleted_count == 1:
            # 204 No Content is the standard for successful deletion.
            # We return an empty string and the status code.
            return make_response("", 204)
        else:
            # ID was valid format, but business doesn't exist
            return make_response(jsonify({"error": "Invalid business ID"}), 404)

    except InvalidId:
        # The ID provided was not a valid 24-character hex string
        return make_response(jsonify({"error": "Invalid ID format"}), 400)


# --- REVIEW ROUTES ---

@app.route("/api/v1.0/businesses/<string:id>/reviews", methods=["GET"])
def fetch_all_reviews(id):
    try:
        # 1. Fetch ONLY the reviews array for the specific business
        business = businesses.find_one(
            {"_id": ObjectId(id)},
            {"reviews": 1, "_id": 0}
        )

        # 2. Check if the business exists
        if business is not None:
            data_to_return = []

            # 3. Handle the 'reviews' list (converting ObjectIds to strings)
            # Use .get() in case the reviews field is missing from the document
            for review in business.get("reviews", []):
                review["_id"] = str(review["_id"])
                data_to_return.append(review)

            return make_response(jsonify(data_to_return), 200)

        else:
            return make_response(jsonify({"error": "Business not found"}), 404)

    except InvalidId:
        return make_response(jsonify({"error": "Invalid business ID format"}), 400)


@app.route("/api/v1.0/businesses/<string:id>/reviews", methods=["POST"])
def add_new_review(id):
    try:
        # 1. Create the new review object
        # We manually generate a unique ID for the review itself
        new_review = {
            "_id": ObjectId(),
            "username": request.form.get("username"),
            "comment": request.form.get("comment"),
            "stars": request.form.get("stars")
        }

        # 2. Use $push to add the review to the 'reviews' array
        result = businesses.update_one(
            {"_id": ObjectId(id)},
            {"$push": {"reviews": new_review}}
        )

        # 3. Check if the business was actually found
        if result.matched_count == 1:
            new_review_link = f"http://localhost:5000/api/v1.0/businesses/{id}/reviews/{str(new_review['_id'])}"
            return make_response(jsonify({"url": new_review_link}), 201)
        else:
            return make_response(jsonify({"error": "Business not found"}), 404)

    except InvalidId:
        return make_response(jsonify({"error": "Invalid business ID format"}), 400)
    except KeyError:
        return make_response(jsonify({"error": "Missing form data (username, comment, or stars)"}), 400)


@app.route("/api/v1.0/businesses/<string:b_id>/reviews/<string:r_id>", methods=["PUT"])
# @jwt_required
def edit_review(b_id, r_id):
    # 1. Use update_one with a filtered positional operator $[elem]
    # This finds the specific review inside the 'reviews' array
    result = businesses.update_one(
        {"_id": ObjectId(b_id)},
        {"$set": {
            "reviews.$[elem].username": request.form.get("username"),
            "reviews.$[elem].comment": request.form.get("comment"),
            "reviews.$[elem].stars": request.form.get("stars")
        }},
        array_filters=[{"elem._id": ObjectId(r_id)}]
    )

    if result.matched_count == 1:
        # Construct the link to the updated resource
        edit_link = f"http://localhost:5000/api/v1.0/businesses/{b_id}/reviews/{r_id}"
        return make_response(jsonify({"url": edit_link}), 200)

    return make_response(jsonify({"error": "Business or Review not found"}), 404)


@app.route("/api/v1.0/businesses/<string:bid>/reviews/<string:rid>", methods=["DELETE"])
def delete_review(bid, rid):
    try:
        # 1. Use $pull to remove the review object with the matching ID from the array
        result = businesses.update_one(
            { "_id" : ObjectId(bid) },
            { "$pull" : { "reviews" : { "_id" : ObjectId(rid) } } }
        )

        # 2. modified_count tells us if a review was actually removed
        if result.modified_count == 1:
            # 204 No Content should return an empty body
            return make_response("", 204)
        else:
            return make_response(jsonify({ "error" : "Review or Business not found" }), 404)

    except InvalidId:
        return make_response(jsonify({ "error" : "Invalid ID format" }), 400)


if __name__ == "__main__":
    app.run(debug=True)