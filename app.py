import os
from datetime import datetime
from bson.objectid import ObjectId
from bson.errors import InvalidId
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "intern_proj")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
students = db["intern"]

def serialize(doc):
    return {
        "_id": str(doc["_id"]),
        "name": doc.get("name"),
        "email": doc.get("email"),
        "age": doc.get("age"),
        "course": doc.get("course"),
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }

@app.route("/")
def index():
    return " Flask backend running"

@app.route("/api/students", methods=["GET"])
def get_all():
    docs = students.find().sort("created_at", -1)
    return jsonify([serialize(d) for d in docs])

@app.route("/api/students/<id>", methods=["GET"])
def get_one(id):
    try:
        d = students.find_one({"_id": ObjectId(id)})
    except InvalidId:
        return jsonify({"error": "Invalid ID"}), 400
    if not d:
        return jsonify({"error": "Not found"}), 404
    return jsonify(serialize(d))

@app.route("/api/students", methods=["POST"])
def create():
    data = request.get_json() or {}
    if not data.get("name") or not data.get("email"):
        return jsonify({"error": "name & email required"}), 400

    now = datetime.utcnow().isoformat()
    new_doc = {
        "name": data["name"],
        "email": data["email"],
        "age": int(data["age"]) if str(data.get("age")).isdigit() else None,
        "course": data.get("course"),
        "created_at": now,
        "updated_at": now
    }
    res = students.insert_one(new_doc)
    return jsonify(serialize(students.find_one({"_id": res.inserted_id}))), 201

@app.route("/api/students/<id>", methods=["PUT"])
def update(id):
    try:
        oid = ObjectId(id)
    except InvalidId:
        return jsonify({"error":"Invalid id"}), 400
    data = request.get_json() or {}
    fields = {}
    for f in ("name","email","age","course"):
        if f in data:
            fields[f] = int(data[f]) if f=="age" and str(data[f]).isdigit() else data[f]
    if not fields:
        return jsonify({"error":"No fields"}),400
    fields["updated_at"]=datetime.utcnow().isoformat()
    r = students.update_one({"_id":oid},{"$set":fields})
    if r.matched_count==0: return jsonify({"error":"Not found"}),404
    return jsonify(serialize(students.find_one({"_id":oid})))

@app.route("/api/students/<id>", methods=["DELETE"])
def delete(id):
    try:
        oid = ObjectId(id)
    except InvalidId:
        return jsonify({"error":"Invalid id"}),400
    r=students.delete_one({"_id":oid})
    if r.deleted_count==0: return jsonify({"error":"Not found"}),404
    return jsonify({"message":"Deleted"})

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)

