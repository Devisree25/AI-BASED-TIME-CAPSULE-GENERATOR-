import sqlite3
from werkzeug.security import generate_password_hash
from textblob import TextBlob

def analyze_sentiment(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity > 0.5:
        return 'joyful', '😊', 'green'
    elif polarity > 0:
        return 'positive', '🙂', 'lightgreen'
    elif polarity == 0:
        return 'neutral', '😐', 'gray'
    elif polarity > -0.5:
        return 'negative', '🙁', 'orange'
    else:
        return 'sad', '😢', 'red'

def save_capsule(title, open_date, password, text_content, files):
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    # Hash the password
    hashed_password = generate_password_hash(password) if password else None
    print(f"password is: {hashed_password}")

    locked = 1 if hashed_password else 0

    # Analyze sentiment (only for text content)
    sentiment_label = sentiment_icon = sentiment_color = None
    if text_content:
        sentiment_label, sentiment_icon, sentiment_color = analyze_sentiment(text_content)

    # Insert into the capsules table
    cursor.execute('''
        INSERT INTO capsules (
            title, creation_date, open_date, password, locked,
            sentiment, icon, color
        ) VALUES (?, datetime('now'), ?, ?, ?, ?, ?, ?)
    ''', (title, open_date, hashed_password, locked,
          sentiment_label, sentiment_icon, sentiment_color))
    
    capsule_id = cursor.lastrowid

    # Insert text content
    if text_content:
        cursor.execute('''
            INSERT INTO contents (capsule_id, content_type, content)
            VALUES (?, ?, ?)
        ''', (capsule_id, 'text', text_content))
    
    # Insert file paths
    for file_path in files:
        cursor.execute('''
            INSERT INTO contents (capsule_id, content_type, content)
            VALUES (?, ?, ?)
        ''', (capsule_id, 'file', file_path))
    
    connection.commit()
    connection.close()

    return capsule_id

def unlock_capsule(capsule_id):
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    cursor.execute('''
        UPDATE capsules
        SET locked = 0
        WHERE id = ?
    ''', (capsule_id,))

    connection.commit()
    connection.close()
