import os
import shutil
import zipfile
import sys

def create_release_package():
    print("=== Secure Model Release Builder ===")
    
    # 1. Configuration
    RELEASE_DIR_NAME = "Secure_Model_Release"
    ZIP_FILE_NAME = "Secure_Model_Release.zip"
    
    # Files to include (Source Path -> Destination Filename)
    # Assuming this script is run from the 'encryption' folder or project root.
    # We will try to find files relative to current working directory.
    
    # Define potential locations for files
    files_to_copy = {
        "interference_pwd.ffpl": "interference_pwd.ffpl",
        "public_key.pem": "public_key.pem",
        "secure_loader.py": "secure_loader.py",
        "run_with_password.py": "run_with_password.py"
    }

    # 2. Setup Build Directory
    if os.path.exists(RELEASE_DIR_NAME):
        shutil.rmtree(RELEASE_DIR_NAME)
    os.makedirs(RELEASE_DIR_NAME)
    print(f"[+] Created build directory: {RELEASE_DIR_NAME}")

    # 3. Copy Files
    missing_files = []
    for filename, dest_name in files_to_copy.items():
        if os.path.exists(filename):
            shutil.copy(filename, os.path.join(RELEASE_DIR_NAME, dest_name))
            print(f"  -> Copied {filename}")
        # Check parent directory if not found in current (common issue if running from subdir)
        elif os.path.exists(os.path.join("..", filename)):
             src = os.path.join("..", filename)
             shutil.copy(src, os.path.join(RELEASE_DIR_NAME, dest_name))
             print(f"  -> Copied {filename} (from parent)")
        # Check encryption subdir if running from root
        elif os.path.exists(os.path.join("encryption", filename)):
             src = os.path.join("encryption", filename)
             shutil.copy(src, os.path.join(RELEASE_DIR_NAME, dest_name))
             print(f"  -> Copied {filename} (from encryption/)")
        else:
            missing_files.append(filename)

    if missing_files:
        print("\n[ERROR] Could not find the following required files:")
        for f in missing_files:
            print(f"  - {f}")
        print("\nPlease make sure you have generated the keys and encrypted the model first.")
        print("Run 'python encrypt_password.py private_key.pem' if you haven't already.")
        
        # Cleanup
        shutil.rmtree(RELEASE_DIR_NAME)
        return

    # 4. Zip It
    print(f"\n[+] Zipping package to {ZIP_FILE_NAME}...")
    with zipfile.ZipFile(ZIP_FILE_NAME, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(RELEASE_DIR_NAME):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, start=RELEASE_DIR_NAME)
                zipf.write(file_path, arcname)
    
    print(f"[SUCCESS] Release package created: {os.path.abspath(ZIP_FILE_NAME)}")
    print("You can now send this zip file to the client.")

    # Optional: Cleanup build dir
    # shutil.rmtree(RELEASE_DIR_NAME)

if __name__ == "__main__":
    create_release_package()
