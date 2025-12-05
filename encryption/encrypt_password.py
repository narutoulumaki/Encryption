import os
import sys
import tarfile
import io
import base64
import getpass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding

def derive_key_from_password(password_str):
    password = password_str.encode()
    salt = b'static_salt_for_password_mode' # Different salt for password mode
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
    if len(sys.argv) < 2:
        print("Usage: python encrypt_password.py <PRIVATE_KEY_PATH> [--password <PASSWORD>]")
        return

    private_key_path = sys.argv[1]

    # Allow non-interactive password for testing: python encrypt_password.py private_key.pem --password secret
    password = None
    if len(sys.argv) >= 4 and sys.argv[2] == '--password':
        password = sys.argv[3]
    else:
        password = getpass.getpass("Enter encryption password: ")
        confirm_password = getpass.getpass("Confirm password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return
        
    files_to_package = ["best.onnx", "config.pbtxt", "labels.txt", "additional_config.yaml"]
    output_filename = "interference_pwd.ffpl"
    
    print("Packaging and signing...")
    
    # 1. Create TAR
    tar_data = create_tar_archive(files_to_package)
    
    # 2. Sign
    signature = sign_data(tar_data, private_key_path)
    
    # 3. Combine
    sig_len = len(signature)
    combined_data = sig_len.to_bytes(4, byteorder='big') + signature + tar_data
    
    # 4. Encrypt
    print("Encrypting...")
    key = derive_key_from_password(password)
    f = Fernet(key)
    encrypted_data = f.encrypt(combined_data)
    
    with open(output_filename, "wb") as file:
        file.write(encrypted_data)
        
    print(f"Encrypted file saved to {output_filename}")

    # 5. Auto-Zip Release Package
    import zipfile
    import shutil
    
    ZIP_FILE_NAME = "Secure_Model_Release.zip"
    print(f"\n[+] Creating Release Package: {ZIP_FILE_NAME}")

    # Files to include in the zip
    # We look for them in current dir or 'encryption/' subdir
    files_to_zip = {
        output_filename: output_filename, # The file we just created
        "public_key.pem": "public_key.pem",
        "secure_loader.py": "secure_loader.py",
        "run_with_password.py": "run_with_password.py",
        "start.bat": "start.bat"
    }

    with zipfile.ZipFile(ZIP_FILE_NAME, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename, dest_name in files_to_zip.items():
            # Try finding the file
            found_path = None
            if os.path.exists(filename):
                found_path = filename
            elif os.path.exists(os.path.join("encryption", filename)):
                found_path = os.path.join("encryption", filename)
            elif os.path.exists(os.path.join("..", filename)): # If running from encryption subdir
                 found_path = os.path.join("..", filename)
            
            if found_path:
                zipf.write(found_path, dest_name)
                print(f"  -> Added {dest_name}")
            else:
                print(f"  [WARNING] Could not find {filename} to add to zip.")

    print(f"[SUCCESS] Zip file created: {os.path.abspath(ZIP_FILE_NAME)}")

    # 6. Cleanup
    print("Cleaning up temporary files...")
    if os.path.exists(output_filename):
        os.remove(output_filename)
        print(f"  -> Removed {output_filename}")
    
    print("\nDone! You can now send 'Secure_Model_Release.zip' to the client.")

if __name__ == "__main__":
    main()
