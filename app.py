from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from dotenv import load_dotenv
import redis
import os
import time
import json
from bson import ObjectId

load_dotenv()

app = Flask(__name__)

# MongoDB Connection
mongo_client = MongoClient(os.getenv("MONGO_URI"))
db = mongo_client[os.getenv("DB_NAME")]
collection = db["users"]

#Redis Connection
redis_client = redis.Redis(
    host = 'localhost',
    port = 6379,
    decode_responses = True # b'cached_data' -> 'cached_data'
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route('/test-redis')
def test_redis():
    redis_client.set("test", "Redis Working") # write to Redis
    value = redis_client.get("test") # read to Redis

    return jsonify({
        "redis-value": value
    })

@app.route('/users', methods=['POST'])
def add_user():
    data = request.json
    collection.insert_one({
        "name": data["name"],
        "email": data["email"]
    })
    redis_client.delete("all_users")

    return jsonify({"message": "User added and cache invalidated"})

@app.route('/users', methods=['GET'])
def get_users():
    start_time = time.time()

    cached_users = redis_client.get("all_users")

    if cached_users: # "Do we already have saved users in fast memory?"
        response_time = round((time.time() - start_time) * 1000, 2)
        redis_client.incr("cache_hits")
        return jsonify({
            "source": "redis cache",
            "response_time_ms": response_time,
            "cache_hits": int(redis_client.get("cache_hits") or 0),
            "users": json.loads(cached_users)
        })

    users = list(collection.find())

    for user in users:
        user["_id"] = str(user["_id"])

    redis_client.setex("all_users", 15, json.dumps(users))
    response_time = round((time.time() - start_time) * 1000, 2)
    return jsonify({
        "source": "mongodb",
        "response_time_ms": response_time,
        "cache_hits": int(redis_client.get("cache_hits") or 0),
        "users": users
    })

@app.route('/users/<id>', methods=['DELETE'])
def delete_user(id):

    collection.delete_one({
        "_id": ObjectId(id)
    })

    redis_client.delete("all_users")

    return jsonify({
        "message": "User deleted and cache invalidated"
    })

@app.route('/users/<id>', methods=["PUT"])
def update_user(id):
    data = request.json

    collection.update_one({"_id" : ObjectId(id)},
        {
            "$set":{
                "name":data["name"],
                "email":data["email"]
            }
        }
    )

    redis_client.delete("all_users")

    return jsonify({
        "message": "User updated and cache invalidated"
    })

@app.route('/clear-cache', methods=['DELETE'])
def clear_cache():
    redis_client.delete("all_users")
    redis_client.delete("all_users")
    redis_client.delete("cache_hits")
    return jsonify({
        "message": "Cache cleared successfully"
    })

if __name__ == '__main__':
    app.run(debug=True)