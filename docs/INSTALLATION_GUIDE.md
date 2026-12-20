# LHR Heritage: Step-by-Step Guide

For Muhammad Hamza Asif (SU92-BSITM-F26-070). Follow the parts in order. Do not skip a part until its check works.

## What you received
`LHR-Heritage.zip` contains the whole project. You need a Windows 10 or 11 computer, internet for the first setup, and about 2 GB of free space.

**What has been tested:** the automated tests and the screens were run on Linux in a web browser. The Windows window, the photo download, the `.exe` build and the `.bat` files have **not** been run yet. You will test them in Parts 4 to 8. If something fails, copy the full error message and send it back for help.

## Part 1: Install the software

### 1.1 Python 3.12
1. Open <https://www.python.org/downloads/windows/> in your browser.
2. Find the latest **Python 3.12** release that offers a **Windows installer (64-bit)** and download it. (3.12 is chosen because the desktop-window library supports it well.)
3. Run the installer. On the first screen tick **Add python.exe to PATH**. Keep the **py launcher** option on.
4. Click **Install Now** and wait for "Setup was successful".
5. Check: press the Windows key, type `cmd`, press Enter, then type:

```
py -3.12 --version
```

You should see `Python 3.12.x`.

### 1.2 Visual Studio Code
1. Download from <https://code.visualstudio.com/> and install. Tick **Add to PATH** and **Open with Code**.
2. Open VS Code. Click the **Extensions** icon on the left (four squares), search **Python** (publisher Microsoft) and click **Install**.

### 1.3 Git
1. Download from <https://git-scm.com/download/win>.
2. Install and keep the default choices.
3. Close and reopen Command Prompt, then check with `git --version`.

## Part 2: Open the project
1. Right-click `LHR-Heritage.zip`, choose **Extract All**, and extract to `Documents`.
2. In VS Code click **File > Open Folder**, choose the `LHR-Heritage` folder that directly contains `main.py`, and click **Select Folder**.
3. Click **Yes, I trust the authors**.
4. Click **Terminal > New Terminal**. In the terminal's drop-down arrow (next to the + sign) choose **Command Prompt**.

**Check:** the left panel shows `main.py`, `app`, `database`, `static` and `setup.bat`.

## Part 3: Set up the virtual environment
A virtual environment is a private box for this project's Python libraries, so they do not disturb other projects.

In the VS Code terminal type:

```
setup.bat
```

This runs three things for you. You can also type them yourself:

| Command | What it does |
|---|---|
| `py -3.12 -m venv .venv` | creates the virtual environment in the `.venv` folder |
| `.venv\Scripts\activate` | switches the terminal to use it |
| `pip install -r requirements-desktop.txt` | installs Flask, Pillow, pywebview and PyInstaller |

Then press **Ctrl+Shift+P**, type **Python: Select Interpreter**, and choose the one containing `.venv`.

## Part 4: Add the photographs
The project does not yet contain photographs. This step downloads freely licensed ones from Wikimedia Commons and saves the creator and licence of each.

```
download_photos.bat
```

The script works with or without the `.venv` folder (any installed Python 3 is enough). On macOS or Linux run `python tools/download_images.py` instead. It can be re-run safely: finished photographs are skipped.

**Publishing on GitHub?** The repository includes a workflow called **Fetch photos**. On GitHub open **Actions > Fetch photos > Run workflow**; GitHub's servers download the photographs and commit them to your repository for you.

Then open `static\images\photos` and **look at every picture**. A search can return the wrong subject. To remove a wrong one, delete the picture file and its `{ ... }` entry in `credits.json`, keeping the commas between the remaining entries correct. If you already opened the app, delete it there under **Manage archive > Images** as well. To add your own, use **Manage archive > Images > Add new** and record where it came from and its licence.

Some places may print "No suitable free photo found". That is normal; they keep the arch drawing.

## Part 5: Run the application
```
run.bat
```

A window titled **LHR Heritage** should open. If no window appears but your browser opens instead, the app still works; see Common errors.

**Check each item:**

- The home page shows 12 landmarks and 6 oral histories.
- Clicking a place opens its history and sources.
- Searching `1947` shows results.
- **Manage archive > Add new** saves a test record, and **Delete** removes it.
- The gallery shows your photographs.

You can also press **F5** in VS Code after opening `main.py` (choose **Python File**).

## Part 6: Run the tests
```
run_tests.bat
```

The last line should be `OK`. Take a screenshot for your report.

## Part 7: Build the Windows program (.exe)
1. Close the running app.
2. Make sure you have done Part 4 first, so the photographs are packed inside.
3. Type `build_exe.bat` and wait a few minutes.
4. Open `dist\LHRHeritage` and double-click `LHRHeritage.exe`.

What the PyInstaller options mean:

| Option | Meaning |
|---|---|
| `--windowed` | no black console window |
| `--name` | name of the program |
| `--icon` | your custom icon |
| `--add-data` | packs the pages, styles, images and starting data |
| `--collect-all webview` | includes all files of the window library |

The program keeps its database in `%LOCALAPPDATA%\LHRHeritage`, so records survive a new version. To start fresh, close the app and delete that folder.

**Keep the whole folder together.** The `.exe` does not work if you copy it out alone.

## Part 8: Desktop shortcut and second-computer test
1. Move the `dist\LHRHeritage` folder somewhere permanent, for example `Documents\Apps`.
2. Right-click `LHRHeritage.exe`, choose **Show more options** (Windows 11), then **Send to > Desktop (create shortcut)**.
3. Copy `release\LHRHeritage-Windows.zip` to another Windows computer **without Python**, extract it and run the `.exe`.
4. Windows SmartScreen may warn about an unknown publisher because the program is not code-signed. For your own build, click **More info > Run anyway**.

The window uses the Microsoft Edge WebView2 Runtime, which Windows 11 includes and most Windows 10 computers already have. If it is missing, install it from Microsoft.

## Part 9: Publish on GitHub

### 9.1 Create the repository
1. Sign up or sign in at <https://github.com>.
2. Click **+** (top right) > **New repository**.
3. Name: `lhr-heritage`. Choose **Public**.
4. Leave **README**, **.gitignore** and **licence** unticked, because you already have them.
5. Click **Create repository**.

### 9.2 Upload your code
In the VS Code terminal, replace the name, email and `YOUR-USERNAME`. The email is visible publicly; GitHub offers a private "noreply" address under **Settings > Emails**.

```
git config --global user.name "Muhammad Hamza Asif"
git config --global user.email "your-email@example.com"
git init
git add .
git status
git commit -m "First version of LHR Heritage"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/lhr-heritage.git
git push -u origin main
```

| Command | What it does |
|---|---|
| `git init` | starts tracking this folder |
| `git add .` | selects all files (`.gitignore` skips the rest) |
| `git status` | lets you check the list before saving |
| `git commit` | saves a snapshot |
| `git remote add` | links to your GitHub repository |
| `git push` | uploads |

A browser window asks you to sign in the first time. **Check** that `.venv`, `dist` and `heritage.db` are not on GitHub.

For later changes:

```
git add .
git commit -m "Describe what changed"
git push
```

### 9.3 Publish the program as a Release
1. On your repository page click **Releases** > **Create a new release** (or **Draft a new release**).
2. Click **Choose a tag**, type `v1.0.0`, and create it.
3. Title: `LHR Heritage 1.0`.
4. Drag `release\LHRHeritage-Windows.zip` into the attachments box.
5. Click **Publish release**.

## Part 10: Common errors

| Problem | Solution |
|---|---|
| `py` is not recognized | Reinstall Python 3.12 with the py launcher, then reopen VS Code. |
| `No suitable Python runtime found` | Python 3.12 is not installed. See Part 1.1. |
| Running scripts is disabled (PowerShell) | Use the **Command Prompt** terminal (Part 2). |
| `setup.bat` is not recognized (PowerShell) | Type `.\setup.bat` or switch to Command Prompt. |
| `No module named flask` | Run `setup.bat` again and select the `.venv` interpreter. |
| pip cannot connect | Check internet; try another network. |
| App opens in the browser, not a window | Install the WebView2 Runtime, then run `.venv\Scripts\python -m pip install --upgrade pywebview`. |
| `.exe` does nothing | Build again without `--windowed` in `build_exe.bat` to see the error text. |
| Antivirus blocks the `.exe` | This can happen with PyInstaller programs. Check the file, then allow it only if you built it yourself. |
| `git push` rejected | You ticked README when creating the repository. Make a new empty one. |
| `remote origin already exists` | `git remote set-url origin <your repository address>` |

## Part 11: Presentation

### Demonstration order (about 5 minutes)
1. Double-click the desktop icon.
2. Home page: state the problem and show the numbers.
3. Open **Wazir Khan Mosque**: show sources and "Where sources differ".
4. Timeline: point out a **Disputed** date.
5. Oral histories: explain they are summaries of published accounts, with links.
6. Search `tile`, then use a filter.
7. Add a test record, edit it, delete it.
8. Show the code in VS Code and the GitHub Release.

### Likely questions and answers
**What problem does it solve?** Lahore's history and memories are scattered across many websites. This keeps them in one searchable offline archive with sources.

**Why Lahore?** I study in Lahore, and it has layers of Mughal, Sikh, British and Partition history.

**How is Python used?** Flask answers requests from the interface, `database.py` talks to SQLite, and `search.py` searches.

**Why is a web app also a desktop app?** pywebview shows the web pages inside a Windows window. The server runs only on this computer (`127.0.0.1`), so no internet is needed.

**How does the database work?** SQLite stores tables in one file. A place points to a category and a period using foreign keys. `record_sources` links records to sources.

**How does search work?** It splits your words and uses SQL `LIKE`. Every word must match. Title matches are ranked first. Values are passed as parameters, which prevents SQL injection.

**How is the GUI structured?** One HTML page, one CSS file, and JavaScript files that draw each section.

**How did you make the .exe?** PyInstaller packs Python, the libraries and my files into one folder.

**How is GitHub used?** To keep versions of the code and to share the program as a Release.

**How was history verified?** Each record links to a source. I compared dates where possible and recorded disagreements. Some references are Wikipedia, so they need further checking.

**Where did you use Generative AI?** An AI assistant (Claude) helped research, write code and write documentation. I installed, tested, reviewed and published it. *Only say this last part after you have actually done it.*

**Before presenting:** open `main.py`, `app/search.py` and `database/schema.sql` and read them until you can explain them. Open the source links yourself. Follow your university's rules on AI use.
