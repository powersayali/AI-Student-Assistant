
# AI Student Assistant 🎓

An AI-powered learning companion designed to help students understand concepts, prepare for examinations, organize study notes, and manage daily learning goals.

## 🚀 Features

### 1. AI Student Chatbot
- AI-powered academic question answering.
- Simple explanation mode.
- Detailed explanation mode.
- Exam-ready 10-mark answer mode.

### 2. Study Note Saver
- Save AI-generated answers as study notes.
- Organize notes by subject and topic.
- View previously saved notes.

### 3. Learning Progress Tracker
- Track the total number of saved notes.
- View subject-wise learning activity.
- Display recently saved notes.

### 4. Smart Study Planner
- Create daily study tasks.
- Assign subjects and study dates.
- Mark tasks as completed.
- Delete tasks when no longer needed.

## 🛠️ Technologies Used

- Python
- Flask
- Google Gemini API
- SQLite
- HTML
- CSS
- JavaScript

## 📁 Project Structure

AI-Student-Assistant/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── notes.html
│   ├── progress.html
│   └── planner.html
│
└── static/
    ├── style.css
    └── script.js

## ⚙️ Installation and Setup

### Step 1: Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

### Step 2: Open the project folder

cd AI-Student-Assistant

### Step 3: Install dependencies

pip install -r requirements.txt

### Step 4: Configure the Gemini API key

Create a `.env` file in the project folder.

Add:

GEMINI_API_KEY=your_api_key_here

Replace the placeholder with your own Gemini API key.

### Step 5: Run the application

python app.py

Open your browser and visit:

http://127.0.0.1:5000

## 🗄️ Database

SQLite is used to store study notes and planner tasks.

The database is initialized automatically when the application starts.

## 🎯 Project Objective

The objective of this project is to develop a centralized AI-powered student learning platform that combines academic assistance, note management, learning activity tracking, and daily study planning.

## 👩‍💻 Developed By

Sayali Pawar

B.Tech - Computer Science and Engineering
