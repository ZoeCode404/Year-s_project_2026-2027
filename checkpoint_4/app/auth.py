import os
from datetime import UTC, datetime, timedelta


import jwt
from pwdlib import PasswordHash

pwd = PasswordHash.recommended()
SECRET = os.environ["JWT_SECRET"]
ALGO = "HS256"

def make_token(sub: str) -> str:
    exp = datetime.now(UTC) + timedelta(minutes=30)
    return jwt.encode({"sub": sub, "exp": exp}, SECRET, algorithm=ALGO)

