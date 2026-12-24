import os
from datetime import datetime, timezone
from functools import lru_cache

import streamlit as st
from bson import ObjectId
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()


@lru_cache(maxsize=1)
def get_database():
    try:
        url = st.secrets.get("MONGO_URL")
    except StreamlitSecretNotFoundError:
        url = None
    url = url or os.getenv("MONGO_URL")
    if not url:
        raise RuntimeError("Database is not configured. Set MONGO_URL.")

    client = MongoClient(url, serverSelectionTimeoutMs=5000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        client.close()
        raise
    return client[os.getenv("MONGO_DB_NAME", "chat_app")]


@lru_cache(maxsize=1)
def get_conversations_collection():
    conversations = get_database()["conversations"]
    conversations.create_index([("user_id", 1), ("updated_at", -1)])
    return conversations


def load_latest_conversation(
    user_id: str,
) -> tuple[str, list[dict[str, str]]] | None:
    conversation = get_conversations_collection().find_one(
        {"user_id": user_id},
        projection={"messages": 1},
        sort=[("updated_at", -1)],
    )
    if conversation is None:
        return None
    return str(conversation["_id"]), conversation["messages"]


def save_conversation_messages(
    user_id: str,
    conversation_id: str | None,
    messages: list[dict[str, str]],
) -> str:
    conversations = get_conversations_collection()
    now = datetime.now(timezone.utc)

    if conversation_id is None:
        result = conversations.insert_one(
            {
                "user_id": user_id,
                "messages": messages,
                "created_at": now,
                "updated_at": now,
            }
        )
        return str(result.inserted_id)

    result = conversations.update_one(
        {"_id": ObjectId(conversation_id), "user_id": user_id},
        {
            "$push": {"messages": {"$each": messages}},
            "$set": {"updated_at": now},
        },
    )
    if result.matched_count != 1:
        raise RuntimeError("Could not find this conversation in your account.")
    return conversation_id