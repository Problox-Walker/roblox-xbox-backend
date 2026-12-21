import time
from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

recent_players = []
pending_commands = []
command_counter = 0

class XboxPlayer(BaseModel):
    userId: int
    username: str
    isTenFootInterface: bool

@app.get("/")
async def home():
    return {
        "status": "Online 24/7!",
        "total_logged": len(recent_players),
        "recent_players": recent_players[-20:],
        "pending_commands": pending_commands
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
    return {"status": "ok", "serverTime": int(time.time())}

# Trigger commands right from your browser URL!
# Example: https://railway.app!
@app.get("/send")
async def send_command(action: str, target: str = "", message: str = ""):
    global command_counter
    command_counter += 1
    cmd = {
        "id": command_counter,
        "action": action.lower(),
        "target": target,
        "message": message,
        "expires": time.time() + 15  # Active for 15 seconds so all game servers catch it
    }
    pending_commands.append(cmd)
    return {"sent": True, "command": cmd}

# Roblox servers poll this endpoint every 3 seconds
@app.get("/api/xbox/commands")
async def get_commands():
    now = time.time()
    # Keep only unexpired commands
    active = [c for c in pending_commands if c["expires"] > now]
    pending_commands[:] = active
    return {"commands": active}
