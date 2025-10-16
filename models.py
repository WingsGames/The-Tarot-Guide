import sqlite3
import random

def get_db_connection():
    conn = sqlite3.connect('oracle.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- User Management ---
def find_or_create_user(google_id, name, email, profile_pic):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE google_id = ?', (google_id,)).fetchone()
    if user is None:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO users (google_id, name, email, profile_pic) VALUES (?, ?, ?, ?)',
            (google_id, name, email, profile_pic)
        )
        conn.commit()
        user_id = cursor.lastrowid
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return user

# --- Deck and Card Management ---
def get_decks():
    """Returns a list of all available decks."""
    conn = get_db_connection()
    decks = conn.execute('SELECT * FROM decks').fetchall()
    conn.close()
    return decks

def get_cards_in_deck(deck_id):
    """Returns a list of all cards in a specific deck."""
    conn = get_db_connection()
    cards = conn.execute('SELECT * FROM cards WHERE deck_id = ?', (deck_id,)).fetchall()
    conn.close()
    return cards

def draw_cards(deck_id, number_of_cards=1):
    """Draws a specified number of random cards from a deck."""
    cards_in_deck = get_cards_in_deck(deck_id)
    if not cards_in_deck:
        return []

    drawn_cards = random.sample(cards_in_deck, min(number_of_cards, len(cards_in_deck)))
    return drawn_cards

# --- Session and Message Management ---
def create_chat_session(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO chat_sessions (user_id) VALUES (?)', (user_id,))
    conn.commit()
    session_id = cursor.lastrowid
    conn.close()
    return session_id

def get_messages(session_id):
    conn = get_db_connection()
    messages = conn.execute(
        'SELECT sender, message FROM messages WHERE session_id = ? ORDER BY timestamp ASC',
        (session_id,)
    ).fetchall()
    conn.close()
    return [dict(msg) for msg in messages]

def save_message(session_id, sender, message):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO messages (session_id, sender, message) VALUES (?, ?, ?)',
        (session_id, sender, message)
    )
    conn.commit()
    conn.close()

def get_session_message_count(session_id):
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(id) FROM messages WHERE session_id = ?', (session_id,)).fetchone()[0]
    conn.close()
    return count

def lock_session(session_id):
    conn = get_db_connection()
    conn.execute('UPDATE chat_sessions SET is_locked = TRUE WHERE id = ?', (session_id,))
    conn.commit()
    conn.close()

def get_user_sessions(user_id):
    conn = get_db_connection()
    sessions = conn.execute(
        'SELECT * FROM chat_sessions WHERE user_id = ? ORDER BY start_time DESC',
        (user_id,)
    ).fetchall()
    conn.close()
    return sessions

def get_session(session_id):
    conn = get_db_connection()
    session = conn.execute('SELECT * FROM chat_sessions WHERE id = ?', (session_id,)).fetchone()
    conn.close()
    return session

def update_user_subscription(user_id, tier):
    conn = get_db_connection()
    conn.execute('UPDATE users SET subscription_tier = ? WHERE id = ?', (tier, user_id))
    conn.commit()
    conn.close()