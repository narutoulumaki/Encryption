import sys
import os
import getpass
import numpy as np

# Try imports
try:
    import cv2
    import onnxruntime
except ImportError:
    cv2 = None
    onnxruntime = None

# -------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------
ENCRYPTED_FILE_NAME = "interference_pwd.ffpl"
# -------------------------------------------------------

def preprocess_image(image_path, input_shape=(640, 640)):
    """
    Reads an image, resizes it to input_shape, and normalizes it.
    Returns: (preprocessed_image, original_image, scale_factor)
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image.")

    # Resize (Simple resize for demo, ideally use Letterbox)
    img_resized = cv2.resize(img, input_shape)
    
    # Convert to float32 and normalize (0-255 -> 0.0-1.0)
    blob = cv2.dnn.blobFromImage(img_resized, 1/255.0, input_shape, swapRB=True, crop=False)
    return blob, img

def main():
    print("\n===========================================")
    print("   SECURE MODEL RUNNER (Password Only)")
    print("===========================================\n")

    # 1. Check Dependencies
    if cv2 is None or onnxruntime is None:
        print("[ERROR] Missing libraries!")
        print("Please run: pip install opencv-python onnxruntime numpy")
        input("Press Enter to exit...")
        return

    # 2. Check Files
    required_files = ["secure_loader.py", "public_key.pem", ENCRYPTED_FILE_NAME]
    missing = [f for f in required_files if not os.path.exists(f)]
    if missing:
        print(f"[ERROR] Missing files: {missing}")
        input("Press Enter to exit...")
        return

    try:
        from secure_loader import SecureLoader
    except ImportError as e:
        print(f"[ERROR] Could not import SecureLoader: {e}")
        input("Press Enter to exit...")
        return

    # 3. Get Password & Load
    print(f"File found: {ENCRYPTED_FILE_NAME}")
    password = getpass.getpass(">> Enter Password to Unlock: ")

    print("\nDecrypting and Verifying...")
    try:
        loader = SecureLoader(ENCRYPTED_FILE_NAME, key_type='password', password=password)
        loader.load()
        print("\n[SUCCESS] Access Granted! Model loaded into RAM.")
    except Exception as e:
        print(f"\n[ACCESS DENIED] {e}")
        input("Press Enter to exit...")
        return

    # 4. Initialize Inference Session
    model_bytes = loader.get_model_bytes()
    try:
        session = onnxruntime.InferenceSession(model_bytes)
        input_name = session.get_inputs()[0].name
        output_names = [o.name for o in session.get_outputs()]
        input_shape = session.get_inputs()[0].shape # e.g. [1, 3, 640, 640]
        
        # Handle dynamic shapes or get height/width
        h, w = 640, 640
        if len(input_shape) == 4:
            h = input_shape[2] if isinstance(input_shape[2], int) else 640
            w = input_shape[3] if isinstance(input_shape[3], int) else 640
            
        print(f"[READY] Model Input: {input_name} {input_shape}")
        
    except Exception as e:
        print(f"[ERROR] Failed to init ONNX session: {e}")
        return

    # 5. Loop for Inference
    import tkinter as tk
    from tkinter import filedialog

    # Hide the main tkinter window
    root = tk.Tk()
    root.withdraw()

    print("\n[READY] Opening file selector...")
    print("Select an image to run inference on (Cancel to exit).")

    while True:
        print("\nWaiting for user selection...")
        file_path = filedialog.askopenfilename(
            title="Select Image for Inference",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if not file_path:
            print("No file selected. Exiting.")
            break

        try:
            # Preprocess
            blob, original_img = preprocess_image(file_path, (w, h))
            
            # Run Inference
            print(f"Running inference on: {os.path.basename(file_path)}")
            outputs = session.run(output_names, {input_name: blob})
            
            # Show Result
            print("[SUCCESS] Inference complete.")
            
            # Draw a simple label on the image to show it was processed
            # (In a real app, you would draw the bounding boxes from 'outputs')
            cv2.putText(original_img, "SECURE MODEL: PROCESSED", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Show Image
            cv2.imshow("Secure Inference Result", original_img)
            print("Press any key on the image window to continue...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            
        except Exception as e:
            print(f"[ERROR] Inference failed: {e}")

    print("\nGoodbye!")

if __name__ == "__main__":
    main()
