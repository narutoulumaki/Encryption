import os
import sys
import tarfile
import io
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding

def derive_key(uuid_str):
    if not uuid_str: return None
    password = uuid_str.encode()
    salt = b'static_salt_for_this_app' 
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password))

def create_tar_archive(files):
    bio = io.BytesIO()
    with tarfile.open(fileobj=bio, mode='w') as tar:
        for file in files:
            if os.path.exists(file):
                tar.add(file)
                print(f"Added {file} to archive")
            else:
                print(f"Warning: {file} not found")
    return bio.getvalue()

def sign_data(data, private_key_path):
    with open(private_key_path, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(), password=None
        )
    
    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature

def main():
    if len(sys.argv) < 3:
        print("Usage: python encrypt_secure.py <TARGET_UUID> <PRIVATE_KEY_PATH>")
        return

    target_uuid = sys.argv[1]
    private_key_path = sys.argv[2]
    
    files_to_package = ["best.onnx", "config.pbtxt", "labels.txt", "additional_config.yaml"]
    output_filename = "interference.ffpl"
    
    print(f"Packaging and signing for Target UUID: {target_uuid}")
    
    # 1. Create TAR
    tar_data = create_tar_archive(files_to_package)
    
    # 2. Sign the TAR data (Integrity check on the content)
    print("Signing data...")
    signature = sign_data(tar_data, private_key_path)
    
    # 3. Combine Signature + Data
    # Format: [4 bytes sig len][signature][data]
    # Or simpler: Just prepend signature. RSA 2048 signature is 256 bytes.
    # Let's use a fixed size header or just prepend since we know key size.
    # But to be safe, let's store len.
    
    sig_len = len(signature)
    combined_data = sig_len.to_bytes(4, byteorder='big') + signature + tar_data
    
    # 4. Encrypt the combined data
    print("Encrypting...")
    key = derive_key(target_uuid)
    f = Fernet(key)
    encrypted_data = f.encrypt(combined_data)
    
    with open(output_filename, "wb") as file:
        file.write(encrypted_data)
        
    print(f"Securely encrypted file saved to {output_filename}")

if __name__ == "__main__":
    main()
