from flask import Flask, jsonify, make_response, request

app = Flask(__name__)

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

# --- BUSINESS ROUTES ---

@app.route("/api/v1.0/businesses", methods=["GET"])
def show_all_businesses():
    return make_response(jsonify(businesses), 200)

@app.route("/api/v1.0/businesses/<int:id>", methods=["GET"])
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