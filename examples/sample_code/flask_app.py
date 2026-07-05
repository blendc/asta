"""A realistic Flask app with routes, models, and helper functions.

Used as a target for AST pattern scanning and dependency graphing.
"""



from __future__ import annotations



import logging

from dataclasses import dataclass

from flask import Flask, jsonify, request



app = Flask(__name__)

logger = logging.getLogger(__name__)





@dataclass

class User:

    """User representation."""



    id: int

    username: str

    email: str

    is_admin: bool = False





                         

USERS = {

    1: User(1, "alice", "alice@example.com", is_admin=True),

    2: User(2, "bob", "bob@example.com"),

}





@app.route("/api/users", methods=["GET"])

def get_users():

    """Retrieve all users."""

    logger.debug("Fetching all users")

    return jsonify([u.__dict__ for u in USERS.values()])





@app.route("/api/users/<int:user_id>", methods=["GET"])

def get_user(user_id: int):

    """Retrieve a single user by ID."""

    logger.debug(f"Fetching user: {user_id}")

    user = USERS.get(user_id)

    if not user:

        return jsonify({"error": "User not found"}), 404

    return jsonify(user.__dict__)





@app.route("/api/users", methods=["POST"])

def create_user():

    """Create a new user."""

    data = request.json

    if not data or "username" not in data or "email" not in data:

        return jsonify({"error": "Missing fields"}), 400



    new_id = max(USERS.keys()) + 1

    new_user = User(

        id=new_id,

        username=data["username"],

        email=data["email"],

        is_admin=data.get("is_admin", False),

    )

    USERS[new_id] = new_user

    logger.info(f"Created user {new_user.username} with ID {new_id}")

    return jsonify(new_user.__dict__), 201





async def async_fetch_external_data(url: str) -> dict:

    """Async helper function to mock external data fetching."""

    import asyncio



    logger.debug(f"Fetching async from {url}")

    await asyncio.sleep(0.1)

    return {"status": "ok", "url": url}





if __name__ == "__main__":

    app.run(debug=True)

