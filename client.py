import socket
import threading
from crypto_utils import decrypt_message, derive_key, encrypt_message

HOST = "127.0.0.1"
PORT = 5555
PSK = "change-this-pre-shared-key"
KEY = derive_key(PSK)


def receive_loop(conn: socket.socket) -> None:
    try:
        file_obj = conn.makefile("r", encoding="utf-8")
        for line in file_obj:
            line = line.strip()
            if not line:
                continue
            try:
                text = decrypt_message(line, KEY)
                print(f"\n{text}\n> ", end="", flush=True)
            except Exception:
                print("\n[WARN] Received unreadable/tampered message.\n> ", end="", flush=True)
    except OSError:
        pass


def main() -> None:
    username = input("Enter username: ").strip() or "Anonymous"
    conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    conn.connect((HOST, PORT))

    # Announce join encrypted
    conn.sendall((encrypt_message(f"/join {username}", KEY) + "\n").encode("utf-8"))

    threading.Thread(target=receive_loop, args=(conn,), daemon=True).start()

    print("Connected. Type messages and press Enter (/quit to exit).")
    try:
        while True:
            msg = input("> ").strip()
            if not msg:
                continue
            if msg == "/quit":
                break
            encrypted = encrypt_message(msg, KEY)
            conn.sendall((encrypted + "\n").encode("utf-8"))
    finally:
        conn.close()


if __name__ == "__main__":
    main()