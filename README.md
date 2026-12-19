# Syntecxhub_Encrypted_Chat_App

A multi-client **Encrypted TCP Chat Application** in Python built for **Syntecxhub — CyberSecurity Week 2 (Project - 1)**. Messages are encrypted with **AES-256-GCM** using a key derived from a pre-shared passphrase (PSK) and a fresh 12-byte nonce (IV) per message, with concurrent client threads and server-side logging.

## Project Structure

```text
Syntecxhub_Encrypted_Chat_App/
├── .gitignore
├── crypto_utils.py
├── server.py
├── client.py
└── README.md
```

## Features

- TCP socket communication (`socket`)
- Multi-client concurrency (`threading`) with lock-protected client lists and log writes
- Authenticated encryption (`AESGCM` from `cryptography`) with `os.urandom(12)` nonces
- Pre-shared key derivation via SHA-256
- Timestamped event and message logging to `chat_log.txt`

## Setup & Usage

1. Install dependencies:
   ```bash
   pip install cryptography
   ```
2. Set a matching `PSK` in both `server.py` and `client.py`.
3. Start the server:
   ```bash
   python server.py
   ```
4. Connect one or more clients (each in its own terminal):
   ```bash
   python client.py
   ```
   - Type a message and press **Enter** to send.
   - Type `/quit` to disconnect.

## Security Notes

- Prototype uses a static PSK rather than ephemeral key exchange (e.g., ECDH) or TLS.
- `chat_log.txt` stores plaintext entries locally and is excluded from Git via `.gitignore`.
