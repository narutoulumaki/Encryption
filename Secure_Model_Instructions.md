# Secure Model Encryption System - User Instructions

These instructions guide you through using the secure encryption system to protect your ONNX models.

## 1. Setup (One Time)
Before starting, generate your unique digital signature keys.

1.  Open a terminal in the project folder.
2.  Run:
    ```bash
    python encryption/keygen.py
    ```
3.  This creates `private_key.pem` (KEEP SECRET) and `public_key.pem` (Share this).

## 2. Encrypt & Package (Your Side)
This step encrypts your model and automatically creates a release zip file.

1.  Run the encryption script:
    ```bash
    python encryption/encrypt_password.py encryption/private_key.pem
    ```
2.  Enter a strong password when prompted.
3.  **Result:** A file named **`Secure_Model_Release.zip`** will be created.

**That's it!** Send `Secure_Model_Release.zip` to your client.

## 3. Client Usage Guide

The client receives `Secure_Model_Release.zip`. They have two ways to use it.

### Option A: Quick Start (Testing the Model)
Use this to verify the model works and see it in action.

1.  **Unzip** the package.
2.  Double-click **`start.bat`**.
3.  Enter the password.
4.  A window will pop up. Select an image to test.
5.  See the result on screen.

### Option B: Integration (Using in Their App)
Use this to integrate the secure model into their own Python application.

1.  Copy these 3 files to their project folder:
    - `interference_pwd.ffpl`
    - `public_key.pem`
    - `secure_loader.py`

2.  In their Python code, load the model like this:

```python
from secure_loader import SecureLoader
import onnxruntime

# 1. Load the Secure Model
loader = SecureLoader("interference_pwd.ffpl", key_type='password', password="THE_PASSWORD")
loader.load() # This decrypts into RAM

# 2. Get the Model Data
model_bytes = loader.get_model_bytes()

# 3. Run Inference (Standard ONNX Runtime)
session = onnxruntime.InferenceSession(model_bytes)
# session.run(...)
```

## Security Notes
- **Integrity**: If anyone modifies the encrypted file, the loader will fail.
- **No Disk Writes**: The model is decrypted only in RAM.
