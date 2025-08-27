import sqlite3

def drop_tables():
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    cursor.execute("DROP TABLE IF EXISTS capsules;")
    cursor.execute("DROP TABLE IF EXISTS contents;")
    cursor.execute("DROP TABLE IF EXISTS predictions;")
    cursor.execute("DROP TABLE IF EXISTS users;")
    
    connection.commit()
    connection.close()
    print("Existing tables dropped successfully.")

def create_tables():
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    # Create table for capsules
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS capsules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            creation_date TEXT NOT NULL,
            open_date TEXT NOT NULL,
            password TEXT, -- Store encrypted password
            locked INTEGER DEFAULT 1, -- 1 = locked, 0 = unlocked
            sentiment TEXT, -- e.g., joyful, sad, neutral
            icon TEXT,      -- emoji like 😊 or 😢
            color TEXT      -- color label like green, red
        )
    ''')

    # Create table for content (linked to capsules)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            capsule_id INTEGER,
            content_type TEXT, -- text, image, video, audio, file, link
            content TEXT, -- Path to file or actual text content
            FOREIGN KEY (capsule_id) REFERENCES capsules (id) ON DELETE CASCADE
        )
    ''')

    # Create table for AI-generated predictions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            capsule_id INTEGER,
            prediction TEXT,
            FOREIGN KEY (capsule_id) REFERENCES capsules (id) ON DELETE CASCADE
        )
    ''')

    # Create table for users (optional for multi-user support)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, -- Store hashed password
            email TEXT
        )
    ''')

    connection.commit()
    connection.close()
    print("Database tables created successfully.")

if __name__ == '__main__':
    drop_tables()
    create_tables()
