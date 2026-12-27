from datetime import datetime
from functools import lru_cache

from pymongo import MongoClient

from config import getSecret

@lru_cache(maxsize=1)
def getDbClient():
    # MongoClient keeps its own connection pool, so one per process is enough
    return MongoClient(getSecret("MONGODB_URI"))

def _getCollection():
    client = getDbClient()
    return client["appdb"]["users"]

class Contact:
    def __init__(self, phone: str, amount: float, name: str = None):
        self.phone = phone
        self.amount = float(amount)
        self.name = name or phone

    def to_mongo(self):
        # shape: [phone, "amount"]
        return [self.phone, f"{self.amount:.2f}"]

    def __repr__(self):
        return f"<Contact {self.name} ({self.phone}): ${self.amount:.2f}>"

def _ensureUserDoc(phoneNum: str):
    col = _getCollection()
    if col.find_one({"phoneNum": phoneNum}) is None:
        col.insert_one({
            "phoneNum": phoneNum,
            "name": "",
            "rating": "",
            "avatarInitials": "",
            "pinnedContacts": [],
            "contacts": [],           # list of [phone, amount_str]
            "cashappUsername": "",
            "venmoUsername": "",
            "zelleUsername": "",
            "accountActivity": []     # list of [date_str, description]
        })

def getUser(phoneNum: str):
    _ensureUserDoc(phoneNum)
    return _getCollection().find_one({"phoneNum": phoneNum})

def updateUserField(phoneNum: str, field: str, value):
    _getCollection().update_one(
        {"phoneNum": phoneNum},
        {"$set": {field: value}},
        upsert=True
    )

def getContacts(phoneNum: str):
    user = getUser(phoneNum)
    raw = user.get("contacts", [])
    contacts = []
    for phone, amt_str in raw:
        other = getUser(phone)
        name = other.get("name") or phone
        contacts.append(Contact(phone, float(amt_str), name))
    return contacts

def setContacts(phoneNum: str, contacts: list[Contact]):
    mongo_list = [c.to_mongo() for c in contacts]
    updateUserField(phoneNum, "contacts", mongo_list)

def getPinnedContacts(phoneNum: str):
    return getUser(phoneNum).get("pinnedContacts", [])

def setPinnedContacts(phoneNum: str, pinned: list[str]):
    updateUserField(phoneNum, "pinnedContacts", pinned)

def getAccountActivity(phoneNum: str):
    return getUser(phoneNum).get("accountActivity", [])

def addAccountActivity(phoneNum: str, description: str, date: str = None):
    if date is None:
        dt = datetime.now()
        date = f"{dt.month}/{dt.day}/{dt.year % 100:02d}"
    _getCollection().update_one(
        {"phoneNum": phoneNum},
        {"$push": {"accountActivity": [date, description]}}
    )

def updateContactAmount(user_phone: str, contact_phone: str, delta: float):
    contacts = getContacts(user_phone)   # list[Contact]
    for c in contacts:
        if c.phone == contact_phone:
            c.amount += delta
            break
    else:
        other = getUser(contact_phone)
        name = other.get("name", contact_phone)
        contacts.append(Contact(contact_phone, delta, name))
    setContacts(user_phone, contacts)

def getUserInfo(phoneNum: str):
    user = getUser(phoneNum)
    contacts = getContacts(phoneNum)
    pinned = getPinnedContacts(phoneNum)
    activity = getAccountActivity(phoneNum)

    return {
        "phoneNum":        user.get("phoneNum"),
        "name":            user.get("name", ""),
        "rating":          user.get("rating", ""),
        "avatarInitials":  user.get("avatarInitials", ""),
        "cashappUsername": user.get("cashappUsername", ""),
        "venmoUsername":   user.get("venmoUsername", ""),
        "zelleUsername":   user.get("zelleUsername", ""),
        "contacts": [
            {"phone": c.phone, "amount": c.amount, "name": c.name}
            for c in contacts
        ],
        "pinnedContacts":  pinned,
        "accountActivity": activity,
    }
