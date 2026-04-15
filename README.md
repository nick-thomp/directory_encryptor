# AES‑GCM Directory Encryption Tool (Python)

A fast, cross‑platform directory encryption/decryption utility built around AES‑256‑GCM.  

---

## Why This Project Exists

I needed a Python implementation that mirrored the architecture and reliability of my Java AES‑GCM tool — 
same design principles, but with noticeably faster encryption speeds. I ran into performance issues using 
Java’s standard encryption library, and Python’s `cryptography` package (backed by optimized C code) 
offered a significant speed advantage.

Most Python encryption scripts are either too small (single‑file demos) or too large (frameworks).  
This project sits in the middle: **a focused, production‑grade utility** with:

- streaming AES‑GCM encryption  
- resumable directory traversal  
- dry‑run and quiet modes  
- secure deletion  
- thread‑pool parallelism  
- clean, testable modules  

---

## Design Principles

- **Predictable behavior** — every file is processed independently; failures never halt the run.  
- **Symmetry** — encrypt and decrypt paths mirror each other exactly.  
- **Transparency** — logs explain what happened and why.  
- **Safety first** — AES‑GCM with unique IVs, authenticated tags, and secure deletion.  
- **No surprises** — dry‑run mode shows exactly what *would* happen.  
- **Resume‑friendly** — already‑processed files are skipped cleanly.  
- **Parallel but controlled** — thread pool with bounded work queue.  
- **Test‑driven** — full pytest suite covering workers, directory traversal, and modes.

---

## Features

- AES‑256‑GCM encryption/decryption  
- Encrypt entire directory trees  
- Resume mode (skip already processed files)  
- Dry‑run mode (simulate without touching disk)  
- Quiet mode (minimal output)  
- Secure deletion of originals  
- Thread‑pool parallelism  
- Cross‑platform (Windows, macOS, Linux)  
- Full test suite (15+ tests)

---

## Installation

```bash
git clone https://github.com/nopqpaws/aes_dir_encryptor
cd directory_encryptor
pip install -r requirements.txt
```

## Quick Start
### Generate a new key
`python3 main.py --new-key keyfile.bin`

### Encrypt a folder
`python3 main.py --encrypt keyfile.bin /path/to/folder`

### Decrypt a folder
`python3 main.py --decrypt keyfile.bin /path/to/folder`

---

## Command-Line Options
```
--encrypt            Encrypt a directory
--decrypt            Decrypt a directory
--new-key            Generate a new AES‑256 key
--password           Encrypt/decrypt the key file
--resume             Skip files already processed
--dry-run            Simulate actions without modifying files
--quiet              Suppress non‑error output
--threads N          Override thread count
--fast-delete        Use fast delete instead of secure overwrite
```

<details><summary><strong>Click to expand project tree</strong></summary>
<br>

```
directory_encryptor/
├── directory/
│   ├── encrypt_directory.py
│   ├── decrypt_directory.py
│   └── config.py
├── workers/
│   ├── encrypt_worker.py
│   └── decrypt_worker.py
├── crypto/
│   ├── aes_gcm.py
│   ├── key_manager.py
│   └── secure_delete.py
├── util/
│   ├── extensions.py
│   └── logging_config.py
│   └── secure_delete.py
├── tests/
│   └── ...
└── main.py
```
</details>

---

### Testing 
`pytest -q`

Expected output: `All tests passed`