# 🎵 Music Mood Studio

## 📌 About the Project

Music Mood Studio is a mood-based music streaming web application that allows users to explore and enjoy songs based on their moods. Users can browse different music collections, play songs, and save their favourite tracks.

The application features a stylish dark purple interface designed to provide a simple and enjoyable music experience.

## ✨ Features

- 🏠 **Home Page** – Dashboard displaying total moods, songs, and favourites.
- 😊 **Explore Music** – Discover songs based on different moods.
- 🎧 **All Songs** – Browse and play all available songs.
- ❤️ **Favourites** – Save and access favourite songs.
- ▶️ **Music Player** – Play songs directly through the application.
- 🎨 **Dark Purple UI** – Attractive and user-friendly design.

## 🛠️ Technologies Used

**Frontend:**
- HTML
- CSS
- JavaScript

**Backend:**
- Python
- FastAPI

**Database:**
- SQLite
- SQLAlchemy (ORM)

## 📂 Project Structure

```text
Music-Mood-Studio/
│
├── main.py
├── music_mood_studio.db
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── songs/
│       └── music files
│
├── templates/
│   ├── home.html
│   ├── moods.html
│   ├── songs.html
│   └── favourites.html
│
└── README.md
```

## ⚙️ How to Run the Project

1. Clone this repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd Music-Mood-Studio
```

3. Install the required packages:

```bash
pip install fastapi uvicorn sqlalchemy jinja2
```

4. Run the application:

```bash
uvicorn main:app --reload
```

5. Open your browser and visit:

```text
http://127.0.0.1:8000
```

## 🎯 Project Objective

The main objective of Music Mood Studio is to create a simple and interactive music platform where users can discover music according to their moods and enjoy their favourite songs in one place.

## 👩‍💻 Developed By

**Akshitha**

Full Stack Python Project
