import socket
import threading
from datetime import datetime
from crypto_utils import decrypt_message, derive_key, encrypt_message

HOST = "127.0.0.1"
PORT = 5555
PSK = "change-this-pre-shared-key"
KEY = derive_key(PSK)
LOG_FILE = "chat_log.txt"

clients = []
clients_lock = threading.Lock()
log_lock = threading.Lock()


def log_message(entry: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with log_lock:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {entry}\n")


def broadcast(encrypted_payload: str, sender_conn: socket.socket | None = None) -> None:
    with clients_lock:
        disconnected = []
        for conn in clients:
            if conn is sender_conn:
                continue
            try:
                conn.sendall((encrypted_payload + "\n").encode("utf-8"))
            except OSError:
                disconnected.append(conn)
        for conn in disconnected:
            clients.remove(conn)
            conn.close()


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    username = f"{addr[0]}:{addr[1]}"
    try:
        file_obj = conn.makefile("r", encoding="utf-8")
        for line in file_obj:
            line = line.strip()
            if not line:
                continue
            try:
                message = decrypt_message(line, KEY)
            except Exception:
                log_message(f"FAILED DECRYPTION from {addr}")
                continue

            if message.startswith("/join "):
                username = message[6:].strip() or username
                notice = f"[SERVER] {username} joined the chat."
                log_message(notice)
                broadcast(encrypt_message(notice, KEY))
                continue

            formatted = f"{username}: {message}"
            log_message(formatted)
            broadcast(encrypt_message(formatted, KEY), sender_conn=conn)
    finally:
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()
        notice = f"[SERVER] {username} left the chat."
        log_message(notice)
        broadcast(encrypt_message(notice, KEY))


def main() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Encrypted Chat Server listening on {HOST}:{PORT}...")

    try:
        while True:
            conn, addr = server.accept()
            with clients_lock:
                clients.append(conn)
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.close()


if __name__ == "__main__":
    main()