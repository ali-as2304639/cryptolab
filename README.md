# CryptoLab: Symmetric vs Asymmetric Encryption

A Python desktop application that lets you experiment with **AES-256-GCM** and **RSA-2048**: encrypt and decrypt messages, watch decryption fail with the wrong key, benchmark both algorithms, and encrypt real files with a hybrid AES + RSA scheme.

Built by a team of five for **CMPS 380 – Cybersecurity Fundamentals** at Qatar University (Fall 2026).

## Features

The app has four tabs:

| Tab | What it shows |
|---|---|
| **AES Encryption** | Generates a 256-bit key and encrypts text with AES-GCM using a fresh 12-byte random nonce. "Use Wrong Key" shows that the GCM authentication tag rejects decryption with any other key |
| **RSA Encryption** | Two independent RSA-2048 key pairs (A and B) with OAEP/SHA-256 padding. Encrypting with public key A and decrypting with private key B fails, while private key A succeeds. Input is limited to the 190-byte OAEP maximum |
| **Performance Benchmark** | Times AES and RSA encryption and decryption over 10 to 1000 repetitions, with a warm-up round, nanosecond timers and a correctness check on every run, then charts the averages with Matplotlib |
| **Hybrid Encryption** | Encrypts any file with a one-time AES-256-GCM key, wraps that key with the recipient's RSA public key, and saves a JSON package (`.cryptolab`) holding the nonce, wrapped key and ciphertext. TLS and PGP use the same pattern |

## Sample benchmark result

10 repetitions on a 31-byte message:

| Operation | Mean time (ms) |
|---|---|
| AES encryption | 0.0098 |
| AES decryption | 0.0048 |
| RSA encryption | 0.0861 |
| RSA decryption | 1.5574 |

On this run, RSA encryption took about **9×** as long as AES encryption, and RSA decryption took about **326×** as long as AES decryption. That gap is why real systems encrypt data with AES and use RSA only to protect the AES key. These are small-message timings on one machine, not general throughput figures.

## Running it

Requires Python 3.10+ (developed on 3.14).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Tech stack

Python · `cryptography` (AESGCM, RSA, OAEP) · Tkinter/ttk · Matplotlib

## Team

Yousof Darwish · **Ali Saleh (project coordinator)** · Mohammed Hani · Ahmed Mahmood Hasan · Omar Mukhtar Nasser
