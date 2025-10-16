import sqlite3

def get_db_connection():
    conn = sqlite3.connect('oracle.db')
    return conn

def clear_data():
    """Clears all data from decks and cards tables."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM cards')
    cursor.execute('DELETE FROM decks')
    conn.commit()
    conn.close()
    print("Cleared existing decks and cards.")

def seed_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- Decks ---
    decks = [
        ('Rider-Waite Tarot', 'The classic 78-card tarot deck.'),
        ('Inspirational Oracle', 'A 44-card deck for daily guidance.'),
        ('Angel Messages', 'A 44-card deck with messages from angels.')
    ]
    cursor.executemany('INSERT INTO decks (name, description) VALUES (?, ?)', decks)
    print(f"Inserted {len(decks)} decks.")

    # --- Cards ---
    # Get deck IDs
    cursor.execute("SELECT id, name FROM decks")
    deck_ids = {name: id for id, name in cursor.fetchall()}

    # Tarot Cards (Sample)
    tarot_cards = [
        (deck_ids['Rider-Waite Tarot'], 'The Fool', 'New beginnings, innocence, spontaneity.', 'images/tarot/fool.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The Magician', 'Manifestation, resourcefulness, power.', 'images/tarot/magician.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The High Priestess', 'Intuition, subconscious, mystery.', 'images/tarot/high_priestess.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The Empress', 'Femininity, beauty, nature, nurturing.', 'images/tarot/empress.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The Emperor', 'Authority, establishment, structure.', 'images/tarot/emperor.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The Hierophant', 'Spiritual wisdom, religious beliefs, conformity.', 'images/tarot/hierophant.jpg'),
        (deck_ids['Rider-Waite Tarot'], 'The Lovers', 'Love, harmony, relationships, values alignment.', 'images/tarot/lovers.jpg'),
    ]

    # Oracle Cards (Sample)
    oracle_cards = [
        (deck_ids['Inspirational Oracle'], 'Believe', 'Have faith in your abilities and the universe.', 'images/oracle/believe.jpg'),
        (deck_ids['Inspirational Oracle'], 'Create', 'Express yourself and bring your ideas to life.', 'images/oracle/create.jpg'),
        (deck_ids['Inspirational Oracle'], 'Shine', 'Let your true self be seen.', 'images/oracle/shine.jpg'),
        (deck_ids['Inspirational Oracle'], 'Listen', 'Pay attention to the whispers of your heart.', 'images/oracle/listen.jpg'),
        (deck_ids['Inspirational Oracle'], 'Grow', 'Embrace change and personal development.', 'images/oracle/grow.jpg'),
    ]

    # Angel Cards (Sample)
    angel_cards = [
        (deck_ids['Angel Messages'], 'Archangel Michael', 'You are protected and guided.', 'images/angels/michael.jpg'),
        (deck_ids['Angel Messages'], 'Archangel Raphael', 'Healing energy surrounds you.', 'images/angels/raphael.jpg'),
        (deck_ids['Angel Messages'], 'Archangel Gabriel', 'A message is coming to you.', 'images/angels/gabriel.jpg'),
        (deck_ids['Angel Messages'], 'Archangel Uriel', 'Trust your inner wisdom.', 'images/angels/uriel.jpg'),
        (deck_ids['Angel Messages'], 'Archangel Jophiel', 'See the beauty in all things.', 'images/angels/jophiel.jpg'),
    ]

    cursor.executemany('INSERT INTO cards (deck_id, name, meaning, image_url) VALUES (?, ?, ?, ?)', tarot_cards)
    cursor.executemany('INSERT INTO cards (deck_id, name, meaning, image_url) VALUES (?, ?, ?, ?)', oracle_cards)
    cursor.executemany('INSERT INTO cards (deck_id, name, meaning, image_url) VALUES (?, ?, ?, ?)', angel_cards)
    print(f"Inserted {len(tarot_cards) + len(oracle_cards) + len(angel_cards)} cards.")


    conn.commit()
    conn.close()

if __name__ == '__main__':
    clear_data()
    seed_database()
    print("Database seeded successfully.")