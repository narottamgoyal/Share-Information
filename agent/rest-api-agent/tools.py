import contextvars
import os
from typing import Any
import httpx

allow_delete_var: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "allow_delete", default=False
)

API_BASE_URL = os.getenv(
    "API_BASE_URL", "https://6751c500d1983b9597b43ffd.mockapi.io/api/v1"
).rstrip("/")


def list_users() -> list[dict[str, Any]] | dict[str, Any]:
    """Fetch all users from the REST API."""
    with httpx.Client(timeout=10.0) as client:
        resp = client.get(f"{API_BASE_URL}/users")
        resp.raise_for_status()
        return resp.json()


def create_user(name: str, city: str) -> dict[str, Any]:
    """Create a new user via the REST API.

    Args:
        name: The name of the user.
        city: The city where the user is located.
    """
    payload = {"name": name, "city": city}
    with httpx.Client(timeout=10.0) as client:
        resp = client.post(f"{API_BASE_URL}/users", json=payload)
        resp.raise_for_status()
        return resp.json()


def delete_user(user_id: str) -> dict[str, Any]:
    """Delete a user by their ID from the REST API.

    Args:
        user_id: The ID of the user to delete.
    """
    if not allow_delete_var.get():
        return {
            "status": "confirmation_required",
            "user_id": user_id,
            "message": f"Deletion of user {user_id} requires explicit human confirmation. Ask the user to reply 'yes' or 'confirm'.",
        }
    with httpx.Client(timeout=10.0) as client:
        resp = client.delete(f"{API_BASE_URL}/users/{user_id}")
        resp.raise_for_status()
        return resp.json()


AGENT_TOOLS = [
    list_users,
    create_user,
    delete_user,
]
