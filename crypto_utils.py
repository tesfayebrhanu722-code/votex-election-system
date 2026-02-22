from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.fernet import Fernet
import os
import hashlib
import secrets

# ---------------------------
# Key generation (admin only)
# ---------------------------
def generate_rsa_keys():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    with open("private_key.pem", "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    with open("public_key.pem", "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

# ---------------------------
# Encrypt vote (fernet via  AES  + RSA)
# ---------------------------

def encrypt_vote(vote_str):
    # 1️⃣ Generate AES key (Fernet key)
    aes_key = Fernet.generate_key()
    f = Fernet(aes_key)

    # 2️⃣ Encrypt vote using AES
    encrypted_vote = f.encrypt(vote_str.encode())

    # 3️⃣ Load RSA public key
    with open("public_key.pem", "rb") as f_pub:
        public_key = serialization.load_pem_public_key(f_pub.read())

    # 4️⃣ Encrypt AES key using RSA
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # 5️⃣ Create vote hash (for verification)
    vote_hash = hashlib.sha256(vote_str.encode()).hexdigest()

    return encrypted_vote, encrypted_key, vote_hash

# ---------------------------
# Secure token generator
# ---------------------------
def generate_secure_token():
    return secrets.token_hex(16)

# ---------------------------
# Run once to generate keys
# ---------------------------
if __name__ == "__main__":
    generate_rsa_keys()
    print("RSA keys generated successfully.")
