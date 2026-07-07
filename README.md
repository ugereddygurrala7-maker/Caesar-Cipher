# 🔐 Caesar Cipher Encryptor & Decryptor

A complete, production-quality Caesar Cipher desktop utility built in Python using **CustomTkinter**. Designed with an elegant, modern dark-themed interface, the application separates core cryptographic logic from the UI components and includes features such as live character tracking, local file processing, logs history, and global hotkeys.

---

## 📋 Table of Contents
1. [Key Features](#-key-features)
2. [Application Architecture](#-application-architecture)
3. [Folder Structure](#-folder-structure)
4. [Technology Stack](#%EF%B8%8F-technology-stack)
5. [Keyboard Shortcuts](#%EF%B8%8F-keyboard-shortcuts)
6. [Installation & Setup](#%EF%B8%8F-installation--setup)
7. [How it Works](#-how-it-works)
8. [Example Usage](#-example-usage)
9. [Future Improvements](#-future-improvements)
10. [License](#-license)

---

## ✨ Key Features

- **Bidirectional Ciphering**: Easily encrypt and decrypt messages using the classical Caesar Cipher algorithm.
- **Robust Input Validation**: Supports any integer shift value (including negative values and values exceeding 26) utilizing mathematical modulo normalization.
- **Modern Dark & Light UI**: Sleek, slate-based card design with smooth rounded buttons, hover transitions, and progress loaders.
- **Character Counter**: Real-time counter tracks exactly how many characters are being processed in the input and output boxes.
- **File IO Support**: Load messages directly from `.txt` files, and save encrypted or decrypted outputs directly to a local `.txt` file.
- **Action History Logging**: Displays previous operations in a sidebar list. Users can load previous results, remove individual entries, or export the history log to a `.csv` file.
- **Interactive Dialogs**: Includes an in-app "Help Guide" describing the math behind the cipher, and an "About" dialog detailing development metadata.

---

## 🏗️ Application Architecture

The application uses an Object-Oriented design separating the visual controls from the mathematical algorithm:

```mermaid
graph TD
    User([User Interacts]) <--> AppUI[app.py: CipherApp UI]
    AppUI -- "1. Pass text and shift" --> CipherCore[cipher.py: CaesarCipher]
    CipherCore -- "2. Normalize shift & process characters" --> CipherCore
    CipherCore -- "3. Return ciphertext / plaintext" --> AppUI
    AppUI -- "Log operations" --> History[(History Logs)]
    AppUI -- "Save / Open" --> FileIO[(Text / CSV Files)]
```

- **`cipher.py`**: Handles character mapping, bounds validation, and mathematical logic.
- **`app.py`**: Handles CustomTkinter widgets initialization, event binding, file handling, and UI layout.

---

## 📁 Folder Structure

```
Caesar-Cipher/
│
├── app.py              # Main Application Entry (GUI & Event Loop)
├── cipher.py           # Core Cryptographic Caesar Cipher Logic
├── requirements.txt    # External Package Dependencies
├── LICENSE             # Project Open-Source Terms (MIT)
├── README.md           # Documentation & Usage Guide
└── assets/             # Subfolder containing window icons and resources
    └── .gitkeep        # Git tracking placeholder file
```

---

## 🛠️ Technology Stack

- **Core Language**: Python 3.8+
- **GUI Engine**: CustomTkinter (built on top of Tkinter)
- **Styling**: Modern dark/light theme utilizing HSL slate colors (`#0F172A`, `#1E293B`, `#3B82F6`)
- **Package Management**: Pip

---

## ⌨️ Keyboard Shortcuts

Save time and execute actions directly from the keyboard:

| Shortcut Key | Action | Description |
| :--- | :--- | :--- |
| `Ctrl + Enter` | **Encrypt** | Run encryption on the input message |
| `Ctrl + Shift + Enter` | **Decrypt** | Run decryption on the input message |
| `Ctrl + C` | **Smart Copy** | Copies output box. If you have an active selection in input, it copies that instead |

---

## ⚙️ Installation & Setup

Follow these simple steps to run the application locally on your machine:

### 1. Clone the Repository
```bash
git clone https://github.com/ynaveensai2112-ui/Caesar-Cipher.git
cd Caesar-Cipher
```

### 2. Install Dependencies
Make sure you have python and pip installed, then execute:
```bash
pip install -r requirements.txt
```

### 3. Start the Application
```bash
python app.py
```

---

## 🧮 How it Works

The Caesar Cipher is a classic substitution cipher where each letter in the plaintext message is shifted a fixed number of positions down or up the alphabet.

### Mathematical Definition
To encrypt a letter $x$ with shift $n$, the mathematical formula is:

$$E_n(x) = (x + n) \pmod{26}$$

To decrypt a ciphertext letter $c$ with shift $n$, the formula is:

$$D_n(c) = (c - n) \pmod{26}$$

### Visual Shifting Example (Shift = 3)
```
Plaintext Letter:  A  B  C  D  E  F ... X  Y  Z
                   │  │  │  │  │  │      │  │  │
Ciphertext Letter: D  E  F  G  H  I ... A  B  C
```

---

## 💡 Example Usage

1. Enter message **"Python 3.10 is great!"** in the Input Box.
2. Set Shift Value to **"5"**.
3. Click **Encrypt** or press `Ctrl + Enter`.
4. Output box displays: **"Udymts 3.10 nx lwjfy!"**.
5. Click **Swap** to move output text into the input field.
6. Click **Decrypt** or press `Ctrl + Shift + Enter` to revert back to your original plaintext.

---

## 🚀 Future Improvements

- **Auto-Brute Force Decoder**: Analyze ciphertext using an English letter frequency dictionary to guess the key.
- **Polyalphabetic Ciphers**: Support more complex algorithms like the Vigenère Cipher.
- **Custom Character Maps**: Support shifting non-English alphabets, numbers, and symbols.
- **Standalone Executables**: Bundle into `.exe` (Windows) and `.app` (macOS) binaries using PyInstaller.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](file:///C:/Users/yella/OneDrive/Documents/caesar%20cipher/LICENSE) file for details.