import traceback
from secure_loader import SecureLoader

def test_machine_mode():
    print("\n--- Testing machine-locked package (interference.ffml) ---")
    try:
        loader = SecureLoader("interference.ffpl", key_type='machine')
        loader.load()
        model = loader.get_model_bytes()
        print(f"Model bytes: {len(model) if model else 0}")
        print(f"Config present: {loader.get_config_str() is not None}")
        print(f"Labels count: {len(loader.get_labels_list()) if loader.get_labels_list() else 0}")
    except Exception as e:
        print("Machine mode failed:")
        traceback.print_exc()

def test_password_mode(pwd):
    print("\n--- Testing password-locked package (interference_pwd.ffml) ---")
    try:
        loader = SecureLoader("interference_pwd.ffml", key_type='password', password=pwd)
        loader.load()
        model = loader.get_model_bytes()
        print(f"Model bytes: {len(model) if model else 0}")
        print(f"Config present: {loader.get_config_str() is not None}")
        print(f"Labels count: {len(loader.get_labels_list()) if loader.get_labels_list() else 0}")
    except Exception as e:
        print("Password mode failed:")
        traceback.print_exc()

if __name__ == '__main__':
    # For password test, update this variable if you used a different test password.
    TEST_PASSWORD = 'testpass'
    test_machine_mode()
    test_password_mode(TEST_PASSWORD)
