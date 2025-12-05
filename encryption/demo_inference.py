import sys
import getpass
from secure_loader import SecureLoader

def main():
    print("=== Secure In-Memory Inference Demo ===")
    
    mode = input("Select mode (1: Machine, 2: Password): ").strip()
    
    try:
        if mode == '1':
            print("Loading using Machine ID...")
            loader = SecureLoader("interference.ffpl", key_type='machine')
            loader.load()
        elif mode == '2':
            pwd = getpass.getpass("Enter password: ")
            print("Loading using Password...")
            loader = SecureLoader("interference_pwd.ffpl", key_type='password', password=pwd)
            loader.load()
        else:
            print("Invalid mode")
            return

        print("\n[SUCCESS] Package loaded and verified in memory!")
        
        # Access data
        model_bytes = loader.get_model_bytes()
        if model_bytes:
            print(f"Model loaded: {len(model_bytes)} bytes")
            # Example: onnxruntime.InferenceSession(model_bytes)
        else:
            print("Model not found in package")
            
        config = loader.get_config_str()
        if config:
            print(f"Config loaded: {len(config)} chars")
            
        labels = loader.get_labels_list()
        if labels:
            print(f"Labels loaded: {len(labels)} labels")
            
        add_config = loader.get_additional_config()
        if add_config:
            print(f"Additional Config loaded: {len(add_config)} chars")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")

if __name__ == "__main__":
    main()
