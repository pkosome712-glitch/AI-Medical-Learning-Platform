AI Medical Learning Platform — MedLearn
======================================

Educational Radiology & Pathology learning website for a university assignment.

IMPORTANT
This is an educational demonstration only. It is NOT a medical diagnosis system and must not be used for patient care or clinical decision-making. All included images are original schematic teaching illustrations, not real patient studies. They are not intended to represent actual diagnostic findings.

FEATURES
- Responsive English-language landing page and navigation
- Radiology: chest X-ray, CT and MRI schematic anatomy cases
- Pathology: normal and dysplastic epithelial tissue schematic comparison
- Zoomable lesson images, structure lists, learning notes, and lesson completion
- 20 multiple-choice questions across Radiology and Pathology
- Beginner, Intermediate, and Advanced difficulty filters; instant explanations and saved scores
- Searchable educational image library and bookmarks
- Local dashboard for quiz history and saved cases
- SQLite persistence, no account or paid service required

RUN ON WINDOWS (Python)
1. Install Python 3.10 or newer from https://www.python.org/downloads/ (enable the Python launcher).
2. Open this folder in File Explorer.
3. In the folder address bar, type cmd and press Enter.
4. Run: py -m pip install -r requirements.txt
5. Run: py app.py
6. The app opens in your default browser at http://127.0.0.1:5000.
   Keep the terminal window open while using the app. Press Ctrl+C to stop it.

BUILD THE STANDALONE WINDOWS EXECUTABLE
1. On Windows, install Python 3.10+ and open this folder in Command Prompt.
2. Run: build_windows.bat
3. The executable will be created at dist\MedLearn.exe.
4. Copy/run the EXE on Windows. It starts the local server and opens the default browser.
   The app stores its SQLite data in your user profile at .ai_medical_learning_platform\learning.db.

Alternative manual build:
  py -m pip install -r requirements.txt
  py -m PyInstaller --noconfirm --clean --onefile --windowed --name MedLearn --add-data "templates;templates" --add-data "static;static" app.py

TESTING
The source app can be checked by running: py app.py
Then open http://127.0.0.1:5000 and test case modals, image zoom, bookmarks, quiz answers, final score, and the dashboard. This project was assembled with cross-platform source code; the Windows EXE must be built and smoke-tested on Windows.

IMAGE SOURCES & LICENSING
All five included SVGs in static/images/ are original schematic illustrations created for this project. They are not copied from clinical databases and are not patient images. You may use and modify these original project illustrations for educational coursework. No third-party medical image assets are bundled.

TECHNOLOGY
Python / Flask · HTML · CSS · JavaScript · SQLite · PyInstaller
