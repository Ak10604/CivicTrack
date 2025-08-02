import sqlite3
import datetime

DATABASE = 'civictrack.db'

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Drop tables to ensure a clean slate for new schema
    cursor.execute('DROP TABLE IF EXISTS progress_updates')
    cursor.execute('DROP TABLE IF EXISTS comments')
    cursor.execute('DROP TABLE IF EXISTS issues')
    cursor.execute('DROP TABLE IF EXISTS users')

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')

    # Create issues table (with new columns: reported_date, image_url)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT NOT NULL,
            location TEXT NOT NULL,
            flags INTEGER DEFAULT 0,
            reporter TEXT NOT NULL,
            reported_date TEXT NOT NULL,
            image_url TEXT -- New column for issue's main image
        )
    ''')

    # Create comments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_id INTEGER NOT NULL,
            comment_text TEXT NOT NULL,
            commenter_username TEXT NOT NULL,
            comment_date TEXT NOT NULL,
            FOREIGN KEY (issue_id) REFERENCES issues (id)
        )
    ''')

    # Create progress_updates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progress_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_id INTEGER NOT NULL,
            admin_username TEXT NOT NULL,
            update_text TEXT NOT NULL,
            update_image_url TEXT, -- New column for progress update image
            update_date TEXT NOT NULL,
            FOREIGN KEY (issue_id) REFERENCES issues (id)
        )
    ''')

    # Insert initial users if they don't exist
    users_to_add = [
        ('local_user', 'local_pass', 'local'),
        ('admin_user', 'admin_pass', 'admin')
    ]
    for username, password, role in users_to_add:
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone() is None:
            cursor.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                           (username, password, role))
            print(f"Added user: {username}")

    # Seed initial issues for demonstration
    issues_to_seed = [
        ('Pothole on Main Road', 'Large pothole causing traffic hazards.', 'Roads', 'Reported', 'Delhi', 'local_user', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '/placeholder.svg?width=400&height=300'),
        ('Broken Streetlight near Park', 'Streetlight not working, area is dark at night.', 'Lighting', 'In Progress', 'Mumbai', 'local_user', (datetime.datetime.now() - datetime.timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'), '/placeholder.svg?width=400&height=300'),
        ('Water Leakage in Sector 10', 'Continuous water leakage from a pipe on the street.', 'Water', 'Reported', 'Delhi', 'local_user', (datetime.datetime.now() - datetime.timedelta(hours=5)).strftime('%Y-%m-%d %H:%M:%S'), '/placeholder.svg?width=400&height=300'),
        ('Garbage Dump near Market', 'Illegal garbage dumping site, causing foul smell.', 'Waste', 'Reported', 'Bangalore', 'local_user', (datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'), '/placeholder.svg?width=400&height=300'),
        ('Damaged Sidewalk', 'Cracked sidewalk making it difficult for pedestrians.', 'Roads', 'Resolved', 'Mumbai', 'admin_user', (datetime.datetime.now() - datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S'), '/placeholder.svg?width=400&height=300')
    ]
    for title, desc, cat, status, loc, reporter, date, img_url in issues_to_seed:
        cursor.execute('SELECT id FROM issues WHERE title = ? AND location = ?', (title, loc))
        if cursor.fetchone() is None:
            cursor.execute('INSERT INTO issues (title, description, category, status, location, reporter, reported_date, image_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                           (title, desc, cat, status, loc, reporter, date, img_url))
            print(f"Added issue: {title} in {loc}")

    conn.commit()
    conn.close()
    print("Database initialized and users/issues seeded.")

if __name__ == '__main__':
    init_db()
