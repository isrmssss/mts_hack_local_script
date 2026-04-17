from fastapi import APIRouter

chat = APIRouter()
config_router = APIRouter()
session = APIRouter()
review = APIRouter()

__all__ = ["chat", "config_router", "session", "review"]