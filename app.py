from datetime import datetime
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
import os
from db_setup import create_tables
from utils import save_capsule

app = Flask(__name__)
app.secret_key = '112233'  # For session and flash messages

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

create_tables()

@app.route('/')
def index():
    return render_template("base.html")

# Create Capsule Route
@app.route('/create', methods=['GET', 'POST'])
def create_capsule():
    if request.method == 'POST':
        title = request.form.get('title')
        open_date = request.form.get('open_date')
        password = request.form.get('password')
        text_content = request.form.get('text_content')

        # Handle file uploads
        files = []
        if 'files' in request.files:
            uploaded_files = request.files.getlist('files')
            for file in uploaded_files:
                if file.filename != '':
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(file_path)
                    files.append(file_path)

        # Save to database using utility function
        capsule_id = save_capsule(title, open_date, password, text_content, files)

        flash('Capsule created successfully!', 'success')
        return redirect(url_for('view_capsule', capsule_id=capsule_id))

    return render_template('create_capsule.html')

# View Capsule Route
@app.route('/capsule/<int:capsule_id>', methods=['GET', 'POST'])
def view_capsule(capsule_id):
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    if request.method == 'POST':
        input_password = request.form.get('password')
        cursor.execute('SELECT * FROM capsules WHERE id = ?', (capsule_id,))
        capsule = cursor.fetchone()

        if capsule:
            id, title, creation_date, open_date, password, locked, sentiment, icon, color = capsule
            if password and not check_password_hash(password, input_password):
                flash('Incorrect password!', 'error')
            else:
                cursor.execute('UPDATE capsules SET locked = 0 WHERE id = ?', (capsule_id,))
                connection.commit()
                flash('Capsule unlocked successfully!', 'success')
                cursor.execute('SELECT * FROM capsules WHERE id = ?', (capsule_id,))
                capsule = cursor.fetchone()
        else:
            flash('Capsule not found!', 'error')
            return redirect(url_for('index'))

    cursor.execute('SELECT * FROM capsules WHERE id = ?', (capsule_id,))
    capsule = cursor.fetchone()

    if not capsule:
        flash('Capsule not found!', 'error')
        return redirect(url_for('index'))

    id, title, creation_date, open_date, password, locked, sentiment, icon, color = capsule

    cursor.execute('SELECT content_type, content FROM contents WHERE capsule_id = ?', (capsule_id,))
    contents = cursor.fetchall()

    connection.close()
    return render_template('view_capsule.html',
                           title=title,
                           creation_date=creation_date,
                           open_date=open_date,
                           contents=contents,
                           locked=locked,
                           sentiment=sentiment,
                           icon=icon,
                           color=color)

# List All Capsules
@app.route('/capsules')
def list_capsules():
    connection = sqlite3.connect('time_capsule.db')
    cursor = connection.cursor()

    cursor.execute('SELECT id, title, creation_date, open_date, locked, sentiment, icon, color FROM capsules')
    capsules = cursor.fetchall()

    connection.close()

    return render_template('list_capsules.html', capsules=capsules)

if __name__ == '__main__':
    app.run(debug=True)
