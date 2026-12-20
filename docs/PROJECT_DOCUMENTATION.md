# LHR Heritage: Project Documentation

**Student:** Muhammad Hamza Asif · **Roll No:** SU92-BSITM-F26-070 · **University:** Superior University, Lahore  
**Degree:** BSIT, First Semester · **Subject:** Generative Artificial Intelligence

## 1. Introduction
LHR Heritage is a Windows application that preserves and presents Lahore's landmarks, history and documented memories. Tagline: *Preserving Lahore's Past, One Story at a Time.*

## 2. Problem statement
Information about Lahore's heritage is spread across many places, often without clear sources, and personal memories of events such as Partition are easily lost.

## 3. Objectives
- Keep places, history and accounts in one local archive.
- Show the source of every researched record.
- Offer offline search and simple record management.
- Deliver a Windows program that does not require Python.

## 4. Scope
Single user, single computer, English interface. No online accounts, audio recording or cloud storage.

## 5. Requirements
**Hardware:** any 64-bit Windows 10 or 11 computer, 4 GB RAM, about 2 GB free for development.
**Software (development):** Python 3.12, VS Code, Git. **Software (users):** WebView2 Runtime.

## 6 and 7. Technologies and why they were chosen
| Technology | Reason |
|---|---|
| Python | required by the assignment and readable for beginners |
| Flask | small web framework |
| HTML, CSS, JavaScript | a modern web-style interface |
| pywebview | shows that interface in a desktop window |
| SQLite | a database in one file, no server |
| Pillow | checks uploaded pictures and draws the icon |
| PyInstaller | builds the `.exe` |
| Git and GitHub | version history and publishing |

The first plan suggested CustomTkinter. A web-style interface was requested later, so Flask and pywebview replaced it. It is still a Python desktop program.

## 8 to 10. VS Code, Python and project setup
See the Step-by-Step Guide, Parts 1 to 3.

## 11. Files and folders
| Path | Purpose |
|---|---|
| main.py | starts the server and opens the window |
| app/ | the program logic |
| database/ | table design and database code |
| data/initial_data.json | researched starting content |
| templates/, static/ | pages, styles, scripts, images |
| assets/icons/app.ico | program icon |
| tools/ | creates content and icon, downloads photos |
| tests/ | automated tests |
| *.bat | one-click setup, run, test, photo download and build |

## 12. Python modules
| Module | What it does |
|---|---|
| main.py | finds program and data folders, starts everything |
| app/__init__.py | web addresses, security checks, add/edit/delete, upload |
| app/entities.py | one description of each record type, used for forms and saving |
| app/validation.py | checks required fields, numbers, dates and links |
| app/queries.py | lists, details, dashboard, references |
| app/search.py | offline search, filters, sorting |
| database/database.py | connects, creates tables, loads starting data and photos |

**Request flow:** the user clicks, JavaScript calls an address such as `/api/search`, Python reads SQLite, returns JSON, and JavaScript draws the result.

## 13. Database design
The tables are `places`, `events`, `oral_histories`, `images`, `sources`, `record_sources`, `categories`, `periods` and `imported_photos`. Places point to a category and a period. `record_sources` connects a source to the claim it supports. Full details: `DATABASE_DESIGN.md`.

## 14. Screenshots
![Home](screenshots/home.png)
![Historical places](screenshots/places.png)
![Place detail](screenshots/detail.png)
![Timeline](screenshots/timeline.png)
![Oral histories](screenshots/stories.png)
![Search](screenshots/search.png)
![Manage archive](screenshots/manage.png)
![Validation messages](screenshots/validation.png)

These were captured before photographs were downloaded, so places show the arch drawing.

## 15. Research methodology
Web pages were searched and read on 14 December 2026. Facts were written in new words and linked to the page. Dates that differ between pages are stated on the record. Institutional pages (UNESCO, Aga Khan Development Network, Punjab government departments, World Monuments Fund) were used where found, with Wikipedia as a secondary reference and newspapers and an archive exhibit for memories.

No interview or quotation was invented. The six oral histories are summaries of published accounts, not recordings or transcripts, and were not independently verified. One Express Tribune article used marks its cover image as AI generated; no image was taken from it.

## 16. Sources and references
The full list with claims is in `SOURCE_REGISTER.md` and on the app's **Sources** page. Publishers: UNESCO, Aga Khan Development Network, Auqaf Department Punjab, Lahore Museum, World Monuments Fund, Dawn, The Express Tribune, The Citizens Archive of Pakistan and Wikipedia.

## 17. Image credits
Photographs are downloaded from Wikimedia Commons by `tools/download_images.py`, which accepts public domain, CC0, CC BY and CC BY-SA licences. Credits are saved in `static/images/photos/credits.json` and shown in the app. The logo and arch drawings were made for this project.

## 18. Testing
17 automated tests cover starting data, source links, search, validation, add/edit/delete, blocked outside requests and upload checking. All passed on Linux. A browser run checked adding and deleting a record, validation messages, search and layout at 900 pixels wide.

| Windows check | Result (fill in) |
|---|---|
| App window opens | |
| Photographs download and appear | |
| All tests pass | |
| `.exe` runs | |
| `.exe` runs on a computer without Python | |

## 19. Error handling and debugging
Forms show a message beside each wrong field. The server returns clear messages for duplicates, missing records and bad pictures. Database changes are rolled back if a step fails. Common setup errors are in the Guide, Part 10.

## 20 and 21. PyInstaller configuration and executable
`build_exe.bat` builds a single-folder program with the icon and data files. See the Guide, Part 7. A single folder starts faster and is more reliable than a single file.

## 22 and 23. Shortcut and GitHub
See the Guide, Parts 8 and 9.

## 24. Challenges and solutions
| Challenge | Solution |
|---|---|
| Sources disagree on dates | the disagreement is written on the record |
| Photographs could not be downloaded in the development environment | a download script that also saves licences |
| Packaged programs cannot reliably write into their own folder | database stored in the user's local app data |
| Deleted downloaded photos would return at restart | a table remembers imported files |

## 25. Conclusion and future improvements
The project provides a sourced, searchable local archive of Lahore's heritage. Future work: Urdu interface, recorded interviews with consent, maps, backup button, and more primary sources.

## Use of Generative AI
A generative AI assistant (Claude) was used to research sources, write the code and draft this documentation. The student is responsible for installing, testing, reviewing and verifying the work.
