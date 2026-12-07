# 🐟 · · AI Quiz

A small true/false quiz made with Python and CustomTkinter.
Type any topic you like and questions will be listed by Claude through the Anthropic API.

## 🐱 · · Screenshots

![screenshot1](screenshots/screenshot1.png)
![screenshot2](screenshots/screenshot2.png)

## 🍊 · · Features

- Quizzes about any topic, in the language you type it in
- Choose between 3, 5 or 10 questions
- Keeps your score and shows the right answer when you get one wrong
- Tries not to repeat questions when you play again
- The window stays responsive while Claude is writing

## 🫐 · · Requirements

- An Anthropic API key ([get one here](https://console.anthropic.com/))
- Python 3.10 or newer (only if you run it from source)

Each quiz uses a little of your API credit, usually less than 1 cent.
The questions are written by AI, so a wrong fact can slip through sometimes.

## 📦 · · Download

Grab the latest version from the [Releases page](../../releases/latest), no Python needed!

- **Windows**: download `Quiz-windows.exe` and double-click it.
  If Windows shows "Windows protected your PC", click **More info → Run anyway** (the app just isn't signed).
- **Linux** (64-bit, Ubuntu 22.04 / Debian 12 or newer): download `Quiz-linux`, then make it runnable and start it:
  ```bash
  chmod +x Quiz-linux
  ./Quiz-linux
  ```

**The app needs your API key.** Save it once so the app finds it every time you open it:

- **Windows** (Command Prompt or PowerShell), then reopen the app:
  ```
  setx ANTHROPIC_API_KEY "your-key-here"
  ```
- **Linux**: add this line to the end of `~/.profile`, then log out and back in:
  ```bash
  export ANTHROPIC_API_KEY="your-key-here"
  ```

## 🪼 · · Run from source

1. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Set your API key as an environment variable:

   ```bash
   # Linux / macOS
   export ANTHROPIC_API_KEY="your-key-here"

   # Windows (PowerShell)
   $env:ANTHROPIC_API_KEY="your-key-here"
   ```

3. Run the app from the same terminal:

   ```bash
   python quiz.py
   ```

## 🌀 · · Customizing

Near the top of `quiz.py` you can change:

- `MODEL`: which Claude model writes the questions
- The colors of the app

## 🩵 · · Built With

- 🐍 Python
- 🎨 [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) for the interface
- 🧠 [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python) for the questions
- 📋 [Pydantic](https://github.com/pydantic/pydantic) to keep Claude's answers in the right format
- 🖼️ [Pillow](https://github.com/python-pillow/Pillow) for the background image
# Your_own_True_False_Quiz
