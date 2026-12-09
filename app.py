# Project: CivicTrack — Made by Ayush Kaushik (https://github.com/Ak10604)
# Copyright (c) 2025 Ayush Kaushik. All Rights Reserved.
# Unauthorized copying, reuse, or redistribution without permission is prohibited.

from flask import Flask, render_template, request, redirect, url_for, session, flash, g
import db # Import our database module
import datetime
import random

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_here_for_production_use_a_strong_random_one' # IMPORTANT: Change this!

# --- Database Connection Management ---
def get_db():
    if 'db' not in g:
        g.db = db.get_db_connection()
    return g.db

@app.teardown_appcontext
def close_db_connection(exception):
    db_conn = g.pop('db', None)
    if db_conn is not None:
        db_conn.close()

# --- Helper for time formatting (no JS) ---
def format_time_ago(dt_str):
    # dt_str is expected in 'YYYY-MM-DD HH:MM:SS' format
    dt_object = datetime.datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
    now = datetime.datetime.now()
    diff = now - dt_object

    seconds = int(diff.total_seconds())
    minutes = seconds // 60
    hours = minutes // 60
    days = hours // 24
    weeks = days // 7
    months = days // 30 # Approximation
    years = days // 365 # Approximation

    if seconds < 60:
        return f"{seconds} seconds ago"
    elif minutes < 60:
        return f"{minutes} minutes ago"
    elif hours < 24:
        return f"{hours} hours ago"
    elif days < 7:
        return f"{days} days ago"
    elif weeks < 4:
        return f"{weeks} weeks ago"
    elif months < 12:
        return f"{months} months ago"
    else:
        return f"{years} years ago"

# List of major Indian cities for the location dropdown
INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Ahmedabad", "Chennai",
    "Kolkata", "Surat", "Pune", "Jaipur", "Lucknow", "Kanpur", "Nagpur",
    "Indore", "Thane", "Bhopal", "Visakhapatnam", "Pimpri-Chinchwad",
    "Patna", "Vadodara", "Ghaziabad", "Ludhiana", "Agra", "Nashik",
    "Faridabad", "Meerut", "Rajkot", "Kalyan-Dombivli", "Vasai-Virar",
    "Varanasi", "Srinagar", "Aurangabad", "Dhanbad", "Amritsar", "Allahabad",
    "Howrah", "Ranchi", "Coimbatore", "Jabalpur", "Gwalior", "Vijayawada",
    "Jodhpur", "Madurai", "Raipur", "Kota", "Guwahati", "Chandigarh",
    "Solapur", "Hubli-Dharwad", "Bareilly", "Moradabad", "Mysore", "Gurgaon",
    "Aligarh", "Jalandhar", "Tiruchirappalli", "Bhubaneswar", "Salem",
    "Mira-Bhayandar", "Thiruvananthapuram", "Bhiwandi", "Saharanpur",
    "Gorakhpur", "Guntur", "Bikaner", "Amravati", "Noida", "Jamshedpur",
    "Bhilai", "Cuttack", "Firozabad", "Kochi", "Nellore", "Bhavnagar",
    "Dehradun", "Durgapur", "Asansol", "Nanded", "Kolhapur", "Ajmer",
    "Gulbarga", "Jamnagar", "Ujjain", "Loni", "Siliguri", "Jhansi",
    "Ulhasnagar", "Jammu", "Sangli-Miraj & Kupwad", "Mangaluru", "Belgaum",
    "Ambattur", "Tirunelveli", "Malegaon", "Gaya", "Jalgaon", "Udaipur",
    "Maheshtala", "Davanagere", "Kozhikode", "Kurnool", "Akola"
]

# --- Routes ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.get_user_by_username(username)
        if user and user['password'] == password: # In a real app, hash passwords!
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Logged in as {username} ({user["role"]})', 'success')
            return redirect(url_for('problems_feed')) # Redirect to the problems feed
        else:
            flash('Invalid username or password', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('role', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('problems_feed')) # Redirect to the problems feed

@app.route('/')
def index_redirect():
    # Redirect root URL to the problems feed
    return redirect(url_for('problems_feed'))

@app.route('/problems')
def problems_feed():
    all_issues = db.get_all_issues()
    filtered_issues = all_issues

    status_filter = request.args.get('status')
    category_filter = request.args.get('category')
    location_filter = request.args.get('location') # New: Location filter from dropdown

    if status_filter and status_filter != 'All':
        filtered_issues = [issue for issue in filtered_issues if issue['status'] == status_filter]
    if category_filter and category_filter != 'All':
        filtered_issues = [issue for issue in filtered_issues if issue['category'] == category_filter]
    if location_filter and location_filter != 'All':
        # Conceptual location filter: check if issue location contains the selected filter
        filtered_issues = [issue for issue in filtered_issues if location_filter.lower() in issue['location'].lower()]

    # Conceptual "problems near me" count based on logged-in user's conceptual location
    problems_near_me_count = 0
    user_conceptual_location = None
    if session.get('username') == 'local_user':
        user_conceptual_location = 'Delhi' # Example for local user
    elif session.get('username') == 'admin_user':
        user_conceptual_location = 'Mumbai' # Example for admin

    if user_conceptual_location:
        for issue in all_issues: # Check against all issues, not just filtered ones
            if user_conceptual_location.lower() in issue.get('location', '').lower():
                problems_near_me_count += 1
    
    # Add formatted time ago to each issue for display
    for issue in filtered_issues:
        issue['time_ago'] = format_time_ago(issue['reported_date'])

    total_issues_count = len(all_issues) # Calculate total issues here

    return render_template('problems_feed.html', # Render the renamed template
                           issues=filtered_issues,
                           current_username=session.get('username'),
                           current_role=session.get('role'),
                           problems_near_me_count=problems_near_me_count,
                           user_conceptual_location=user_conceptual_location,
                           selected_status=status_filter,
                           selected_category=category_filter,
                           selected_location=location_filter, # Pass selected location to template
                           indian_cities=INDIAN_CITIES, # Pass cities list to template
                           total_issues_count=total_issues_count) # Pass total issues count

@app.route('/report', methods=['GET', 'POST'])
def report_issue():
    if 'username' not in session or session['role'] != 'local':
        flash('You must be logged in as a local user to report an issue.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        category = request.form['category']
        location = request.form['location'] # Now from a select dropdown
        
        reported_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Generate a more descriptive placeholder image URL with query
        image_query = f"{category} {title}".replace(" ", "%20") # URL-encode the query
        image_url = "/static/placeholder.svg"  # ✅ RIGHT


        db.add_issue(title, description, category, location, session['username'], reported_date, image_url)
        flash('Issue reported successfully!', 'success')
        return redirect(url_for('problems_feed'))
    return render_template('report_issue.html', 
                           current_username=session.get('username'),
                           indian_cities=INDIAN_CITIES)

@app.route('/issue/<int:issue_id>')
def view_issue(issue_id):
    issue = db.get_issue_by_id(issue_id)
    if issue:
        issue['time_ago'] = format_time_ago(issue['reported_date']) # Add formatted time
        comments = db.get_comments_for_issue(issue_id)
        for comment in comments:
            comment['time_ago'] = format_time_ago(comment['comment_date']) # Format comment time
        
        progress_updates = db.get_progress_updates_for_issue(issue_id)
        for update in progress_updates:
            update['time_ago'] = format_time_ago(update['update_date']) # Format update time

        return render_template('issue_detail.html',
                               issue=issue,
                               comments=comments,
                               progress_updates=progress_updates, # Pass progress updates
                               current_username=session.get('username'),
                               current_role=session.get('role'))
    flash('Issue not found', 'error')
    return redirect(url_for('problems_feed'))

@app.route('/issue/<int:issue_id>/update_status', methods=['POST'])
def update_issue_status(issue_id):
    if 'username' not in session or session['role'] != 'admin':
        flash('You must be logged in as an admin to update issue status.', 'warning')
        return redirect(url_for('login'))

    issue = db.get_issue_by_id(issue_id)
    if issue:
        new_status = request.form['status']
        db.update_issue_status(issue_id, new_status)
        flash(f'Issue #{issue_id} status updated to {new_status}', 'success')
    else:
        flash('Issue not found', 'error')
    return redirect(url_for('view_issue', issue_id=issue_id))

@app.route('/issue/<int:issue_id>/flag', methods=['POST'])
def flag_issue(issue_id):
    if 'username' not in session:
        flash('You must be logged in to flag an issue.', 'warning')
        return redirect(url_for('login'))

    issue = db.get_issue_by_id(issue_id)
    if issue:
        new_flags = issue['flags'] + 1
        db.update_issue_flags(issue_id, new_flags)
        flash(f'Issue #{issue_id} flagged. Total flags: {new_flags}', 'info')
        # Conceptual auto-hide for admin review
        if new_flags >= 3: # Example threshold
            flash(f'Issue #{issue_id} has reached {new_flags} flags and may be reviewed by an admin.', 'warning')
    else:
        flash('Issue not found', 'error')
    return redirect(url_for('view_issue', issue_id=issue_id))

@app.route('/issue/<int:issue_id>/add_comment', methods=['POST'])
def add_comment_route(issue_id):
    if 'username' not in session:
        flash('You must be logged in to add a comment.', 'warning')
        return redirect(url_for('login'))
    
    comment_text = request.form['comment_text']
    if not comment_text.strip():
        flash('Comment cannot be empty.', 'error')
        return redirect(url_for('view_issue', issue_id=issue_id))

    commenter_username = session['username']
    comment_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    db.add_comment(issue_id, comment_text, commenter_username, comment_date)
    flash('Comment added successfully!', 'success')
    return redirect(url_for('view_issue', issue_id=issue_id))

@app.route('/issue/<int:issue_id>/add_progress_update', methods=['POST'])
def add_progress_update_route(issue_id):
    if 'username' not in session or session['role'] != 'admin':
        flash('You must be logged in as an admin to add a progress update.', 'warning')
        return redirect(url_for('login'))
    
    update_text = request.form['update_text']
    if not update_text.strip():
        flash('Progress update text cannot be empty.', 'error')
        return redirect(url_for('view_issue', issue_id=issue_id))

    admin_username = session['username']
    update_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Generate a placeholder image for the progress update
    update_image_query = f"work%20progress%20{update_text.split(' ')[0]}".replace(" ", "%20")
    update_image_url = f"/placeholder.svg?width=300&height=200" # Added query
    
    db.add_progress_update(issue_id, admin_username, update_text, update_image_url, update_date)
    flash('Progress update added successfully!', 'success')
    return redirect(url_for('view_issue', issue_id=issue_id))


# To run the Flask application:
# 1. Ensure you have Flask installed (`pip install Flask`).
# 2. Run `python database.py` once to initialize the database and seed users.
#    (If you ran it before, and it created the tables, you might need to delete civictrack.db
#     and run it again to get the new columns/tables, or manually add them.)
# 3. Then, run `flask run` from your terminal in the project directory.
# 4. Open your browser and go to `http://127.0.0.1:5000/`
if __name__ == '__main__':
    print("CivicTrack | Made by Ayush Kaushik (https://github.com/Ak10604) - All Rights Reserved")
    app.run(debug=True)
