from flask import Flask, jsonify, make_response

app = Flask(__name__)

# Your expanded dataset
businesses = [
    {"id": 1, "name": "The Anchor", "town": "Portstewart", "rating": 5, "reviews": []},
    {"id": 2, "name": "Copper", "town": "Coleraine", "rating": 4, "reviews": []},
    {"id": 3, "name": "Lost & Found", "town": "Coleraine", "rating": 5, "reviews": []},
    {"id": 4, "name": "The Ramble Inn", "town": "Antrim", "rating": 3, "reviews": []},
    {"id": 5, "name": "Ground Espresso", "town": "Ballymena", "rating": 4, "reviews": []}
]

# 1. Your new versioned API route
@app.route("/api/v1.0/businesses", methods=["GET"])
def show_all_businesses():
    return make_response(jsonify(businesses), 200)

# 2. Dynamic route to get a single business by ID
@app.route("/api/v1.0/businesses/<int:id>", methods=["GET"])
def show_one_business(id):
    business = next((item for item in businesses if item["id"] == id), None)
    if business:
        return make_response(jsonify(business), 200)
    return make_response(jsonify({"error": "Business not found"}), 404)

# 3. Fixed the 'if' statement logic (added underscores and removed spaces)
if __name__ == "__main__":
    app.run(debug=True)