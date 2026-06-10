import os
import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

VAULT_FILE = "vault.enc"
SALT_FILE = "salt.bin"


def generate_key(password):
    if not os.path.exists(SALT_FILE):
        salt = os.urandom(16)
        open(SALT_FILE, "wb").write(salt)
    else:
        salt = open(SALT_FILE, "rb").read()

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=390000,
    )

    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return Fernet(key)


def load_vault(cipher):
    if not os.path.exists(VAULT_FILE):
        return {}

    try:
        data = cipher.decrypt(open(VAULT_FILE, "rb").read())
        return json.loads(data.decode())
    except:
        return None


def save_vault(cipher, vault):
    data = json.dumps(vault).encode()
    encrypted = cipher.encrypt(data)
    open(VAULT_FILE, "wb").write(encrypted)
