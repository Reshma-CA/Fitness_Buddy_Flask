from flask import Blueprint, render_template, request, redirect, url_for,flash
from werkzeug.security import generate_password_hash, check_password_hash
from .model import User
from . import db
from flask_login import login_user, logout_user, login_required
import re

auth = Blueprint('auth', __name__)

@auth.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        repassword = request.form.get('repassword', '')

        # 1. Check empty fields
        if not name or not email or not password or not repassword:
            flash("All fields are required")
            return redirect(url_for('auth.signup'))

        # 2. Validate username length
        if len(name) < 3 or len(name) > 30:
            flash("Username must be between 3 and 30 characters")
            return redirect(url_for('auth.signup'))

        # 3. Validate username format
        if not re.fullmatch(r'[A-Za-z0-9_]+', name):
            flash("Username can contain only letters, numbers and underscores")
            return redirect(url_for('auth.signup'))

        # 4. Check valid email format
        if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            flash("Please enter a valid email address")
            return redirect(url_for('auth.signup'))

        # 5. Check duplicate username
        user = User.query.filter_by(name=name).first()

        if user:
            flash("Username already exists")
            return redirect(url_for('auth.signup'))

        # 6. Check duplicate email
        existing_email = User.query.filter_by(email=email).first()

        if existing_email:
            flash("Email already exists")
            return redirect(url_for('auth.signup'))

        # 7. Validate password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters")
            return redirect(url_for('auth.signup'))

        # 8. Check password confirmation
        if password != repassword:
            flash("Passwords do not match")
            return redirect(url_for('auth.signup'))

        # 9. Hash password and create user
        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Signup successful")

        return redirect(url_for('auth.login'))

    return render_template('signup.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        # 1. Get username and password from the form
        name = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # 2. Check empty fields
        if not name or not password:
            flash("Username and password are required")
            return redirect(url_for('auth.login'))

        # 3. Find the user in the database
        user = User.query.filter_by(name=name).first()

        # 4. Check whether the user exists
        if not user:
            flash("Username does not exist")
            return redirect(url_for('auth.login'))

        # 5. Verify the password
        if not check_password_hash(user.password, password):
            flash("Incorrect password")
            return redirect(url_for('auth.login'))

        # 6. Log in the user
        login_user(user)

        flash("Login successful")
        return redirect(url_for('main.profile'))

    return render_template('login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))


