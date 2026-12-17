# python-termuxxx

A Python script template built for **Termux** on Android and edited in **Visual Studio Code**.

## Prerequisites

- **Editor:** Visual Studio Code (with the Python and Markdown extensions recommended)
- **Runtime:** [Termux](https://termux.dev/) on Android with Python 3 and Git installed

## Setup in VS Code

1. Open the project folder in VS Code:
   ```bash
   code python-termuxxx
   ```
2. Create and edit your `README.md` and Python script (`main.py`) in the editor.
3. Preview the rendered documentation in VS Code with `Ctrl+Shift+V` (or `Cmd+Shift+V` on macOS).
4. Stage, commit, and push your changes via the VS Code Source Control panel or integrated terminal:
   ```bash
   git add README.md main.py
   git commit -m "Add README and starter script"
   git push origin main
   ```

## Running on Termux

1. Update Termux packages and install Python and Git:
   ```bash
   pkg update && pkg upgrade -y
   pkg install python git -y
   ```
2. Clone the repository and run the script:
   ```bash
   git clone https://github.com/lazybabylon/python-termuxxx.git
   cd python-termuxxx
   python main.py
   ```
3. *(Optional)* Grant Android storage access if your script needs it:
   ```bash
   termux-setup-storage
   ```

## Project Structure

```text
python-termuxxx/
├── main.py          # Main Python script for Termux
├── requirements.txt # Optional Python dependencies
└── README.md        # Project documentation
```

## License

MIT License
