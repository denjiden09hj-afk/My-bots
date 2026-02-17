import requests
import config
import json

def kick_user(chat_id, user_id):
    uid = f"{user_id}@c.us" if "@" not in user_id else user_id
    url = f"{config.API_URL}/waInstance{config.ID_INSTANCE}/removeGroupParticipant/{config.API_TOKEN_INSTANCE}"
    r = requests.post(url, json={"chatId": chat_id, "participantChatId": uid}, timeout=10)
    return r.status_code

def save_muted_user(user_id):
    try:
        with open("database/muted_users.json", "r") as f:
            muted = json.load(f)
    except: muted = []
    
    if user_id not in muted:
        muted.append(user_id)
        with open("database/muted_users.json", "w") as f:
            json.dump(muted, f)

def remove_muted_user(user_id):
    try:
        with open("database/muted_users.json", "r") as f:
            muted = json.load(f)
        if user_id in muted:
            muted.remove(user_id)
            with open("database/muted_users.json", "w") as f:
                json.dump(muted, f)
    except: pass

