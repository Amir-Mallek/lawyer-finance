# Windows setup

## Build a standalone EXE

1. Install Python 3.11+ on Windows and check "Add Python to PATH".
2. Open Command Prompt in this project folder.
3. Create and activate a virtual environment:

   py -3 -m venv .venv
   .venv\Scripts\activate

4. Install dependencies:

   pip install -r requirements.txt

5. Build the portable app:

   .venv\Scripts\python.exe build_windows.py

6. The EXE will be in `dist\LawyerFinance.exe`.

## Run it

- Double-click `dist\LawyerFinance.exe`.
- For automatic startup after login, place a shortcut to `dist\LawyerFinance.exe` in the Windows Startup folder.

## Data location

- The SQLite database is stored in an `instance` folder next to the EXE.
- That means your data stays with the app and survives restarts.