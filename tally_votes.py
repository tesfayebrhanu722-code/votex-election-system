from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.fernet import Fernet
from models import Vote
from app import create_app, db

app = create_app()
with app.app_context():
    private_key = serialization.load_pem_private_key(
        open("private_key.pem", "rb").read(),
        password=None
    )

    for vote in Vote.query.all():
        # Decrypt AES key
        aes_key = private_key.decrypt(
            vote.encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        f = Fernet(aes_key)
        decrypted_vote = f.decrypt(vote.encrypted_vote)
        print(decrypted_vote.decode())
