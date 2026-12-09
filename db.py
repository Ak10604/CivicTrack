# Project: CivicTrack — Made by Ayush Kaushik (https://github.com/Ak10604)
# Copyright (c) 2025 Ayush Kaushik. All Rights Reserved.
# Unauthorized copying, reuse, or redistribution without permission is prohibited.

import sqlite3
import datetime

DATABASE = 'civictrack.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row # This allows accessing columns by name
    return conn

def get_user_by_username(username):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return user

def get_all_issues():
    conn = get_db_connection()
    issues = conn.execute('SELECT * FROM issues ORDER BY id DESC').fetchall()
    conn.close()
    return [dict(issue) for issue in issues] # Convert Row objects to dictionaries

def get_issue_by_id(issue_id):
    conn = get_db_connection()
    issue = conn.execute('SELECT * FROM issues WHERE id = ?', (issue_id,)).fetchone()
    conn.close()
    return dict(issue) if issue else None

def add_issue(title, description, category, location, reporter, reported_date, image_url):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO issues (title, description, category, status, location, reporter, reported_date, image_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                   (title, description, category, 'Reported', location, reporter, reported_date, image_url))
    conn.commit()
    issue_id = cursor.lastrowid
    conn.close()
    return issue_id

def update_issue_status(issue_id, new_status):
    conn = get_db_connection()
    conn.execute('UPDATE issues SET status = ? WHERE id = ?', (new_status, issue_id))
    conn.commit()
    conn.close()

def update_issue_flags(issue_id, new_flags):
    conn = get_db_connection()
    conn.execute('UPDATE issues SET flags = ? WHERE id = ?', (new_flags, issue_id))
    conn.commit()
    conn.close()

def add_comment(issue_id, comment_text, commenter_username, comment_date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO comments (issue_id, comment_text, commenter_username, comment_date) VALUES (?, ?, ?, ?)',
                   (issue_id, comment_text, commenter_username, comment_date))
    conn.commit()
    conn.close()

def get_comments_for_issue(issue_id):
    conn = get_db_connection()
    comments = conn.execute('SELECT * FROM comments WHERE issue_id = ? ORDER BY comment_date ASC', (issue_id,)).fetchall()
    conn.close()
    return [dict(comment) for comment in comments]

def add_progress_update(issue_id, admin_username, update_text, update_image_url, update_date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO progress_updates (issue_id, admin_username, update_text, update_image_url, update_date) VALUES (?, ?, ?, ?, ?)',
                   (issue_id, admin_username, update_text, update_image_url, update_date))
    conn.commit()
    conn.close()

def get_progress_updates_for_issue(issue_id):
    conn = get_db_connection()
    updates = conn.execute('SELECT * FROM progress_updates WHERE issue_id = ? ORDER BY update_date ASC', (issue_id,)).fetchall()
    conn.close()
    return [dict(update) for update in updates]
