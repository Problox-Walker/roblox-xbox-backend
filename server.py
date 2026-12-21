import os
import time
from datetime import datetime
from fastapi import FastAPI, Request
from pydantic import BaseModel

app = FastAPI()

# Store recent Xbox joins in memory so you can view them in your browser
recent_players = []

class XboxPlayer(BaseModel):
    userId: int
    username: str
    isTenFootInterface: bool

@app.get("/")
async def home():
    return {
        "status": "Online 24/7!",
        "total_logged": len(recent_players),
        "recent_players": recent_players[-20:]
    }

@app.post("/api/xbox/sync")
async def sync_xbox_player(player: XboxPlayer):
    entry = {
        "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "username": player.username,
        "userId": player.userId,
        "isXbox": player.isTenFootInterface
    }
    recent_players.append(entry)
    print(f"[XBOX SYNC] {entry}", flush=True)
    return {"status": "ok", "serverTime": int(time.time())}
