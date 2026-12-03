from pathlib import Path

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session


# PROJECT PATHS

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SONGS_DIR = STATIC_DIR / "songs"

DATABASE_URL = f"sqlite:///{(BASE_DIR / 'music_mood_studio.db').as_posix()}"


# DATABASE CONNECTION

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# DATABASE SESSION

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# MOOD MODEL

class Mood(Base):
    __tablename__ = "moods"

    id = Column(Integer, primary_key=True, index=True)
    mood_name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255))


# SONG MODEL

class Song(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, index=True)
    song_name = Column(String(100), nullable=False)
    artist = Column(String(100))
    genre = Column(String(50))
    mood_id = Column(Integer, ForeignKey("moods.id"))
    audio_url = Column(String(255))
    image_url = Column(String(255))


# FAVOURITE MODEL

class Favourite(Base):
    __tablename__ = "favourites"

    id = Column(Integer, primary_key=True, index=True)
    song_id = Column(
        Integer,
        ForeignKey("songs.id"),
        unique=True
    )


# CREATE TABLES

Base.metadata.create_all(bind=engine)


# FASTAPI APPLICATION

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# ADD MOODS

def add_moods():

    db = SessionLocal()

    moods = [
        ("happy", "Feel-good songs"),
        ("sad", "Emotional songs"),
        ("energetic", "High-energy songs"),
        ("relaxed", "Calm songs")
    ]

    for name, description in moods:

        existing = db.query(Mood).filter(
            Mood.mood_name == name
        ).first()

        if not existing:
            db.add(
                Mood(
                    mood_name=name,
                    description=description
                )
            )

    db.commit()
    db.close()


# ADD SONGS

def add_songs():

    db = SessionLocal()

    song_data = [
        {
            "name": "Butta Bomma",
            "artist": "Armaan Malik",
            "genre": "Melody",
            "mood": "happy",
            "file": "butta_bomma.mp3"
        },
        {
            "name": "Channa Mereya",
            "artist": "Arijit Singh",
            "genre": "Romantic",
            "mood": "sad",
            "file": "channa_mereya.mp3"
        },
        {
            "name": "Naatu Naatu",
            "artist": "Rahul Sipligunj",
            "genre": "Energetic",
            "mood": "energetic",
            "file": "naatu_naatu.mp3"
        },
        {
        "name": "Kesariya",
        "artist": "Arijit Singh",
        "genre": "Romantic",
        "mood": "relaxed",
        "file": "kesariya.mp3"
        }
    ]

    for item in song_data:

        mood = db.query(Mood).filter(
            Mood.mood_name == item["mood"]
        ).first()

        if not mood:
            continue

        audio_file = SONGS_DIR / item["file"]

        audio_url = (
            f"/static/songs/{item['file']}"
            if audio_file.is_file()
            else None
        )

        existing = db.query(Song).filter(
            Song.song_name == item["name"]
        ).order_by(Song.id).first()

        if existing:

            existing.artist = item["artist"]
            existing.genre = item["genre"]
            existing.mood_id = mood.id
            existing.audio_url = audio_url

        else:

            song = Song(
                song_name=item["name"],
                artist=item["artist"],
                genre=item["genre"],
                mood_id=mood.id,
                audio_url=audio_url
            )

            db.add(song)

    db.commit()

    # Remove duplicate song records

    all_songs = db.query(Song).order_by(Song.id).all()

    seen = set()

    for song in all_songs:

        key = song.song_name.strip().lower()

        if key in seen:

            db.query(Favourite).filter(
                Favourite.song_id == song.id
            ).delete(synchronize_session=False)

            db.delete(song)

        else:
            seen.add(key)

    db.commit()
    db.close()


# INSERT INITIAL DATA

add_moods()
add_songs()


# HOME PAGE

@app.get("/")
def home(
    req: Request,
    db: Session = Depends(get_db)
):

    return templates.TemplateResponse(
        request=req,
        name="home.html",
        context={
            "total_moods": db.query(Mood).count(),
            "total_songs": db.query(Song).count(),
            "total_favourites": db.query(Favourite).count()
        }
    )


# EXPLORE MOODS

@app.get("/moods")
def explore(
    req: Request,
    db: Session = Depends(get_db)
):

    moods = db.query(Mood).all()

    return templates.TemplateResponse(
        request=req,
        name="explore.html",
        context={"moods": moods}
    )


# SONGS BASED ON MOOD

@app.get("/moods/{mood_name}")
def mood_songs(
    mood_name: str,
    req: Request,
    db: Session = Depends(get_db)
):

    mood = db.query(Mood).filter(
        Mood.mood_name.ilike(mood_name)
    ).first()

    if mood is None:
        raise HTTPException(
            status_code=404,
            detail="Mood not found"
        )

    songs = db.query(Song).filter(
        Song.mood_id == mood.id
    ).all()

    return templates.TemplateResponse(
        request=req,
        name="songs.html",
        context={
            "songs": songs,
            "heading": mood.mood_name.title() + " Songs"
        }
    )


# ALL SONGS

@app.get("/songs")
def all_songs(
    req: Request,
    db: Session = Depends(get_db)
):

    songs = db.query(Song).all()

    return templates.TemplateResponse(
        request=req,
        name="songs.html",
        context={
            "songs": songs,
            "heading": "All Songs"
        }
    )


# FAVOURITES PAGE

@app.get("/favourites")
def show_favourites(
    req: Request,
    db: Session = Depends(get_db)
):

    favourites = db.query(Favourite).all()

    song_ids = [fav.song_id for fav in favourites]

    songs = []

    if song_ids:

        songs = db.query(Song).filter(
            Song.id.in_(song_ids)
        ).all()

    return templates.TemplateResponse(
        request=req,
        name="fav.html",
        context={"songs": songs}
    )


# ADD TO FAVOURITES

@app.get("/add-favourite/{song_id}")
def add_favourite(
    song_id: int,
    db: Session = Depends(get_db)
):

    song = db.query(Song).filter(
        Song.id == song_id
    ).first()

    if not song:
        raise HTTPException(
            status_code=404,
            detail="Song not found"
        )

    existing = db.query(Favourite).filter(
        Favourite.song_id == song_id
    ).first()

    if not existing:

        db.add(Favourite(song_id=song_id))
        db.commit()

    return RedirectResponse(
        url="/favourites",
        status_code=303
    )


# REMOVE FROM FAVOURITES

@app.get("/remove-favourite/{song_id}")
def remove_favourite(
    song_id: int,
    db: Session = Depends(get_db)
):

    favourite = db.query(Favourite).filter(
        Favourite.song_id == song_id
    ).first()

    if favourite:
        db.delete(favourite)
        db.commit()

    return RedirectResponse(
        url="/favourites",
        status_code=303
    )


# CHECK MP3 FILE

@app.get("/check-audio/{filename}")
def check_audio(filename: str):

    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    file_path = SONGS_DIR / filename

    return {
        "file_exists": file_path.is_file(),
        "file_size": (
            file_path.stat().st_size
            if file_path.is_file()
            else 0
        )
    }