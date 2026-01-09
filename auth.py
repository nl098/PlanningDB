import functools
import mysql.connector

from flask import(Blueprint, flash, g, redirect, render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from planningdb_fe.db import get_db

# calls html blueprint
bp = Blueprint('auth',__name__,url_prefix='/auth')

# login page
@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password =  request.form['password']
        db = get_db()
        db.reconnect()
        cur = db.cursor(dictionary=True)
        error = None
        cur.execute('SELECT * FROM tblPasswords WHERE Username = %s', (username,))
        user = cur.fetchone()
        if user is None:
            error = 'Incorrect username'
        elif user['Password'] is None:
            flash('User not registered - redirected to Register page')
            return redirect(url_for('auth.register'))
        # add in clause to check if password is blank - take to register page?
        elif not user['Password'] == password:
            error = 'Incorrect password'

        if error is None:
            session.clear()
            session['user_id'] = user['Username']
            return redirect(url_for('index'))
        
        flash(error)

    return render_template('auth/login.html')

@bp.route('/register', methods=('GET','POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        db.reconnect()
        cur = db.cursor(dictionary=True)
        error = None
        if not username:
            error = 'Username is required'
        elif not password:
            error = 'Password is required'
        elif error is None:
            try: 
                cur.execute(
                    "INSERT INTO tblPasswords (Username, Password) VALUES (%s, %s)",
                    (username, password),
                )
                cur.commit()
                flash('User added \nContact RT Computing to set permissions')
            except mysql.connector.IntegrityError:
                # user entry already exists - try updating password
                cur.execute("""
                           UPDATE tblPasswords
                           SET Password = %s
                           WHERE Username = %s
                            """,
                            (password,username))
                cur.commit()
                flash('User exists - password updated')

    return render_template('auth/register.html')

# checks user auth status for every view
@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        db = get_db()
        db.reconnect()
        cur = db.cursor(dictionary=True)
        cur.execute('SELECT * FROM tblPasswords WHERE Username = %s', (user_id,))
        g.user = cur.fetchone()

# require login for specific views
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view

# logout
@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))