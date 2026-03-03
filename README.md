# 🗂️ File Organizer Desktop App

A desktop utility built with Python and Tkinter that automatically organizes messy folders by sorting files into categorized subfolders.

## ✨ Features
- Auto-sorts files into folders: Images, Videos, Documents, Audio, Code, Archives, Others
- Live preview before organizing — see where each file will go
- Undo last organization action
- Real-time activity log
- Handles duplicate filenames automatically
- Multi-threaded — UI stays responsive during large folder operations

## 🛠️ Tech Stack
- Python 3.11
- Tkinter (GUI)
- os & shutil (File handling)
- threading (Non-blocking UI)

## 🚀 How to Run

1. Clone the repo
   git clone https://github.com/yourusername/file-organizer.git

2. No installations needed — uses Python standard library only

3. Run the app
   python main.py

## 📁 Project Structure
file-organizer/
├── main.py        # Full application code
├── README.md      # Project documentation
└── finance.db     # Auto-created on first run

## 💡 What I Learned
- Building desktop GUIs with Tkinter
- File system operations using os and shutil
- OOP design for desktop applications
- Threading to keep UI non-blocking
