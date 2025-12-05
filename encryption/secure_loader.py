import os
import tarfile
import io
import base64
import subprocess
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding

class SecureLoader:
    def __init__(self, encrypted_file_path, key_type='machine', password=None, public_key_path='public_key.pem'):
        self.encrypted_file_path = encrypted_file_path
        self.key_type = key_type
        self.password = password
        self.public_key_path = public_key_path
        self.files = {} # Stores file content in memory: filename -> bytes

    def _get_machine_uuid(self):
        try:
            cmd = 'wmic csproduct get uuid'
            uuid = subprocess.check_output(cmd).decode().split('\n')[1].strip()
            return uuid
        except Exception as e:
            raise Exception(f"Error getting UUID: {e}")

    def _derive_key(self, secret, salt):
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(secret.encode()))

    def _verify_signature(self, data, signature):
        if not os.path.exists(self.public_key_path):
            raise FileNotFoundError(f"Public key not found at {self.public_key_path}")
            
        with open(self.public_key_path, "rb") as key_file:
            public_key = serialization.load_pem_public_key(key_file.read())
            
        try:
            public_key.verify(
                signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            print(f"Signature verification failed: {e}")
            return False

    def load(self):
        if not os.path.exists(self.encrypted_file_path):
            raise FileNotFoundError(f"Encrypted file not found: {self.encrypted_file_path}")

        # 1. Derive Key
        if self.key_type == 'machine':
            uuid = self._get_machine_uuid()
            key = self._derive_key(uuid, b'static_salt_for_this_app')
        elif self.key_type == 'password':
            if not self.password:
                raise ValueError("Password must be provided for password mode")
            key = self._derive_key(self.password, b'static_salt_for_password_mode')
        else:
            raise ValueError("Invalid key_type. Must be 'machine' or 'password'")

        # 2. Decrypt
        f = Fernet(key)
        with open(self.encrypted_file_path, "rb") as file:
            encrypted_data = file.read()
        
        try:
            decrypted_data = f.decrypt(encrypted_data)
        except Exception:
            raise Exception("Decryption failed. Wrong key/password or corrupted file.")

        # 3. Verify Integrity
        sig_len = int.from_bytes(decrypted_data[:4], byteorder='big')
        signature = decrypted_data[4:4+sig_len]
        tar_data = decrypted_data[4+sig_len:]

        if not self._verify_signature(tar_data, signature):
            raise Exception("Integrity check failed! File signature is invalid.")

        # 4. Unpack to Memory
        bio = io.BytesIO(tar_data)
        with tarfile.open(fileobj=bio, mode='r') as tar:
            for member in tar.getmembers():
                if member.isfile():
                    f = tar.extractfile(member)
                    if f:
                        self.files[member.name] = f.read()
        
        return self

    def get_file_bytes(self, filename):
        return self.files.get(filename)

    def get_model_bytes(self):
        return self.get_file_bytes("best.onnx")

    def get_config_str(self):
        data = self.get_file_bytes("config.pbtxt")
        return data.decode('utf-8') if data else None

    def get_labels_list(self):
        data = self.get_file_bytes("labels.txt")
        if data:
            return data.decode('utf-8').splitlines()
        return None
    
    def get_additional_config(self):
        data = self.get_file_bytes("additional_config.yaml")
        return data.decode('utf-8') if data else None
