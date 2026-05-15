import sqlite3
import bcrypt
import os

from dotenv import load_dotenv

# ===== LOAD ENV =====

load_dotenv()

DB_PATH = os.getenv(
    "DB_PATH",
    "database/otakuzone.db"
)

# ===== CREATE DATABASE FOLDER =====

os.makedirs(
    os.path.dirname(DB_PATH),
    exist_ok=True
)

# ===== CONNECT =====

conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()

# Enable foreign keys
conn.execute("PRAGMA foreign_keys = ON")

# =========================================================
# USERS TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    username TEXT,

    email TEXT UNIQUE,

    password BLOB,

    google_id TEXT UNIQUE,

    birthdate TEXT,

    age INTEGER,

    address TEXT,

    gender TEXT,

    bio TEXT,

    role TEXT DEFAULT 'user',

    two_factor_enabled INTEGER DEFAULT 0,

    email_verified INTEGER DEFAULT 0,

    profile_image TEXT
);
""")

# =========================================================
# ANIME TABLE (UPDATED)
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS anime (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT,
    category TEXT,
    description TEXT,

    image_url TEXT,
    trailer_url TEXT,
    streaming_link TEXT,

    rating REAL,
    release_year TEXT,
    studio TEXT,
    status TEXT
);
""")

# =========================================================
# EPISODES TABLE (UPDATED)
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS episodes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    anime_id INTEGER NOT NULL,

    episode_number INTEGER NOT NULL,

    title TEXT,

    video_url TEXT,

    duration TEXT,

    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (anime_id)
    REFERENCES anime(id)
    ON DELETE CASCADE,

    UNIQUE(anime_id, episode_number)
);
""")

# =========================================================
# FAVORITES TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS favorites (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    anime_id INTEGER,

    FOREIGN KEY (user_id)
    REFERENCES users(id)
    ON DELETE CASCADE,

    FOREIGN KEY (anime_id)
    REFERENCES anime(id)
    ON DELETE CASCADE
);
""")

# =========================================================
# LOGIN ATTEMPTS TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS login_attempts (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    email TEXT NOT NULL,

    attempt_time TEXT NOT NULL,

    success INTEGER DEFAULT 0
);
""")

# =========================================================
# PASSWORD RESET TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS password_reset_codes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    email TEXT NOT NULL,

    code TEXT NOT NULL,

    created_at TEXT NOT NULL,

    expires_at TEXT NOT NULL,

    used INTEGER DEFAULT 0
);
""")

# =========================================================
# TWO FACTOR TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS two_factor_codes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    email TEXT NOT NULL,

    code TEXT NOT NULL,

    created_at TEXT NOT NULL,

    expires_at TEXT NOT NULL,

    used INTEGER DEFAULT 0
);
""")

# =========================================================
# EMAIL VERIFICATION TABLE
# =========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS email_verification_codes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    email TEXT NOT NULL,

    code TEXT NOT NULL,

    created_at TEXT NOT NULL,

    expires_at TEXT NOT NULL,

    used INTEGER DEFAULT 0,

    user_data TEXT
);
""")

# =========================================================
# INSERT SAMPLE USERS
# =========================================================

def insert_user(
    name,
    username,
    email,
    password,
    role="user"
):

    hashed_pw = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    cursor.execute("""
        INSERT OR IGNORE INTO users (
            name,
            username,
            email,
            password,
            role,
            two_factor_enabled,
            email_verified
        )

        VALUES (?, ?, ?, ?, ?, 0, 1)
    """, (
        name,
        username,
        email,
        hashed_pw,
        role
    ))


# ===== ADMIN ACCOUNT =====

insert_user(
    "Admin",
    "admin",
    "admin@otakuzone.com",
    "admin123",
    "admin"
)

# ===== TEST USER =====

insert_user(
    "Test User",
    "testuser",
    "user@otakuzone.com",
    "user123",
    "user"
)

# =========================================================
# SAMPLE ANIME DATA
# =========================================================

anime_samples = [
    (
        "Bleach: Thousand-Year Blood War",
        "Action, Supernatural",
        "Ongoing",
        "Ichigo Kurosaki faces Quincy invasion.",
        "https://cdn.myanimelist.net/images/anime/1764/126627.jpg",
        "https://www.youtube.com/watch?v=78WIYzX_m98",
        "https://www.crunchyroll.com/series/G63VGG2NY/bleach",
        9.1,
        "2022",
        "Studio Pierrot",
        "Airing"
    ),
    (
        "Naruto Shippuden",
        "Action, Adventure",
        "Completed",
        "Naruto's journey to become Hokage.",
        "https://cdn.myanimelist.net/images/anime/1565/111305.jpg",
        "https://www.youtube.com/watch?v=22R0j8UKRzY",
        "https://www.crunchyroll.com/series/GYQ4MW246/naruto-shippuden",
        8.7,
        "2007",
        "Studio Pierrot",
        "Finished"
    ),
]

cursor.executemany("""
INSERT OR IGNORE INTO anime (
    title,
    genre,
    category,
    description,
    image_url,
    trailer_url,
    streaming_link,
    rating,
    release_year,
    studio,
    status
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", anime_samples)

# =========================================================
# SAMPLE EPISODES
# =========================================================

episode_samples = [

    # Bleach Episodes
    (
        1,
        1,
        "The Blood Warfare Begins",
        "https://www.youtube.com/watch?v=78WIYzX_m98",
        "24:00"
    ),

    (
        1,
        2,
        "The Fire",
        "https://www.youtube.com/watch?v=78WIYzX_m98",
        "24:00"
    ),

    # Naruto Episodes
    (
        2,
        1,
        "Naruto Returns",
        "https://www.youtube.com/watch?v=22R0j8UKRzY",
        "23:00"
    ),

    (
        2,
        2,
        "Akatsuki Appears",
        "https://www.youtube.com/watch?v=22R0j8UKRzY",
        "23:00"
    ),
]

cursor.executemany("""
INSERT OR IGNORE INTO episodes (

    anime_id,
    episode_number,
    title,
    video_url,
    duration

)

VALUES (?, ?, ?, ?, ?)
""", episode_samples)

# =========================================================
# SAVE
# =========================================================

conn.commit()

conn.close()

# =========================================================
# DONE
# =========================================================

print("====================================")
print(" OtakuZone Database Setup Complete ")
print("====================================")

print("Users table created")
print("Anime table updated")
print("Episodes table updated")
print("Favorites table created")
print("Security tables initialized")

print("")

print("SE2 SAFE MODE ENABLED")
print("- No local anime video storage")
print("- Uses external URLs only")
print("- Uses trailer links")
print("- Uses online anime images")

print("")

print("Sample admin account:")
print("Email: admin@otakuzone.com")
print("Password: admin123")

print("")

print("Sample user account:")
print("Email: user@otakuzone.com")
print("Password: user123")