import os
import subprocess
import tarfile
import io
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding

def get_machine_uuid():
    try:
        cmd = 'wmic csproduct get uuid'
        uuid = subprocess.check_output(cmd).decode().split('\n')[1].strip()
        return uuid
    except Exception as e:
        print(f"Error getting UUID: {e}")
        return None

def derive_key(uuid_str):
    if not uuid_str: return None
    password = uuid_str.encode()
    salt = b'static_salt_for_this_app'
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password))

def verify_signature(data, signature, public_key_path):
    with open(public_key_path, "rb") as key_file:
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

def main():
    input_filename = "interference.ffpl"
    public_key_path = "public_key.pem" # Expected to be present
    
    if not os.path.exists(input_filename):
        print(f"{input_filename} not found.")
        return
    if not os.path.exists(public_key_path):
        print(f"{public_key_path} not found. Cannot verify integrity.")
        return

    uuid = get_machine_uuid()
    if not uuid:
        print("Could not retrieve machine UUID. Aborting.")
        return

    print(f"Machine UUID: {uuid}")
    key = derive_key(uuid)
    f = Fernet(key)
    
    try:
        with open(input_filename, "rb") as file:
            encrypted_data = file.read()
        
        # 1. Decrypt
        decrypted_data = f.decrypt(encrypted_data)
        
        # 2. Extract Signature and Data
        sig_len = int.from_bytes(decrypted_data[:4], byteorder='big')
        signature = decrypted_data[4:4+sig_len]
        tar_data = decrypted_data[4+sig_len:]
        
        # 3. Verify Signature
        print("Verifying integrity...")
        if verify_signature(tar_data, signature, public_key_path):
            print("Integrity verified! This file is authentic.")
            
            # 4. Unpack
            bio = io.BytesIO(tar_data)
            with tarfile.open(fileobj=bio, mode='r') as tar:
                tar.extractall()
                print("Extracted files:")
                for member in tar.getnames():
                    print(f" - {member}")
        else:
            print("CRITICAL ERROR: Integrity check failed! The file may have been tampered with or replaced.")
            # Do not unpack
            
    except Exception as e:
        print(f"Error during processing: {e}")

if __name__ == "__main__":
    main()
