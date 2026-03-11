# Byo Chat Dev (BCD)

A **ChatGPT-style desktop AI chatbot for software developers**, built with **Python only** using **PyQt6**.

**Developed by Tonde**  
Portfolio: https://tonde-portfolio.vercel.app

---

## What is BCD?

**Byo Chat Dev (BCD)** is a desktop AI assistant designed to help you with day-to-day software development tasks such as debugging, explaining code, generating examples, and answering general questions.

BCD supports:

- Chat-style conversations with **context/memory**
- A modern dark UI inspired by ChatGPT
- Code blocks formatted with a **Copy** button
- Commands like `/help` and `/clear`
- Optional **Smart Mode** using a local model via **Ollama**

---

## Screens & UX

- Left sidebar: chat history
- Main chat: messages
- Bottom composer: pill input bar
- Typing indicator: `BCD is thinking...`

---

## Features

### Chat Interface

- ChatGPT-style layout
- Sidebar for chat sessions
- Scrollable chat
- User messages and assistant messages
- Modern dark theme

### Developer AI Assistant

BCD can assist with:

- Python
- JavaScript / TypeScript
- React / React Native
- Next.js
- HTML / CSS / Tailwind
- Firebase
- APIs
- Git
- Debugging, explaining code, generating examples

### Conversation Memory

BCD retains the current conversation context and uses recent messages as dialog context.

### Grammar & Typos

BCD performs lightweight text normalization to better interpret intent from imperfect grammar and common typos.

### Commands

- `/help` show capabilities and Smart Mode setup
- `/clear` clear current chat

---

## Requirements

- Python 3.10+ (recommended)
- Windows (tested), macOS/Linux should also work with PyQt6

Dependencies (in `requirements.txt`):

- PyQt6
- requests

---

## Install

From the repository root:

```powershell
python -m pip install -r requirements.txt
```

---

## Run

From the repository root:

```powershell
python -m bcd.main
```

Important:

- Always run from the **repo root**.
- Running from inside the `bcd/` directory can fail because Python will not resolve the `bcd` package correctly.

---

## Smart Mode (Local AI via Ollama)

BCD can use **Ollama** to run a local model for smarter natural language answers.

### 1) Install Ollama

https://ollama.com

### 2) Pull a model

Recommended (great for coding):

```powershell
ollama pull qwen2.5-coder:7b
```

If responses are too slow, try a smaller model:

```powershell
ollama pull qwen2.5-coder:1.5b
# or
ollama pull llama3.2:3b
```

### 3) Ensure Ollama is running

Ollama on Windows typically runs in the background after installation.

If you run:

```powershell
ollama serve
```

and you get a port error like:

- `listen tcp 127.0.0.1:11434: bind: Only one usage of each socket address...`

that usually means **Ollama is already running**.

### 4) Configure BCD (optional)

BCD reads these environment variables:

- `BCD_OLLAMA_URL` (default: `http://localhost:11434`)
- `BCD_OLLAMA_MODEL` (default: `qwen2.5-coder:7b`)
- `BCD_OLLAMA_TIMEOUT` (default: `35` seconds)

Example (PowerShell):

```powershell
$env:BCD_OLLAMA_MODEL = "qwen2.5-coder:1.5b"
python -m bcd.main
```

---

## Troubleshooting

### 1) App says "offline fallback mode"

This means BCD could not reach Ollama.

- Confirm Ollama is installed
- Confirm it is running
- Confirm the server responds on `http://localhost:11434`

### 2) The assistant "thinks" too long

- Use a smaller model (`qwen2.5-coder:1.5b` or `llama3.2:3b`)
- Reduce `BCD_OLLAMA_TIMEOUT`

### 3) "No module named 'bcd'"

You are likely running Python from the wrong working directory.

Correct:

```powershell
# from repo root
python -m bcd.main
```

Incorrect:

```powershell
cd bcd
python -m bcd.main
```

---

## Project Structure

```text
bcd/
├── main.py
├── ui/
│   ├── chat_window.py
│   ├── sidebar.py
│   ├── message_widget.py
├── core/
│   ├── ai_engine.py
│   ├── conversation_memory.py
└── utils/
    ├── grammar_helper.py
```

---

## Developer

Developed by **Tonde**  
Portfolio: https://tonde-portfolio.vercel.app

---

## License

Copyright © Tonderai Kawere  
All rights reserved.
