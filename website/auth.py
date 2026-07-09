from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from flask_login import login_user, login_required, logout_user, current_user
import datetime
from datetime import timezone

auth = Blueprint('auth', __name__)

MAX_LOGIN_ATTEMPTS = 3
LOCKOUT_MINUTES = 5

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user:
            # Check lockout
            if user.lockout_until and user.lockout_until > datetime.datetime.now(timezone.utc):
                remaining = (user.lockout_until - datetime.datetime.now(timezone.utc)).total_seconds() / 60
                flash(f'Your account is locked for {LOCKOUT_MINUTES} minutes due to {MAX_LOGIN_ATTEMPTS} failed attempts. You have {int(remaining)} minutes before the account is unlocked.', category='error')
                return render_template("login.html", user=current_user)
            elif user.lockout_until and user.lockout_until <= datetime.datetime.now(timezone.utc):
                # Lockout expired
                user.failed_login_attempts = 0
                user.lockout_until = None
                db.session.commit()

            if check_password_hash(user.password, password):
                # Success
                user.failed_login_attempts = 0
                user.lockout_until = None
                db.session.commit()
                flash('Logged in successfully!', category='success')
                session.permanent = True # Uses PERMANENT_SESSION_LIFETIME
                login_user(user, remember=True)
                return redirect(url_for('views.home'))
            else:
                user.failed_login_attempts += 1
                if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                    user.lockout_until = datetime.datetime.now(timezone.utc) + datetime.timedelta(minutes=LOCKOUT_MINUTES)
                    db.session.commit()
                    flash(f'Your account is locked for {LOCKOUT_MINUTES} minutes due to {MAX_LOGIN_ATTEMPTS} failed attempts.', category='error')
                else:
                    db.session.commit()
                    attempts_left = MAX_LOGIN_ATTEMPTS - user.failed_login_attempts
                    if attempts_left == 1:
                        flash(f'Incorrect password. You have {attempts_left} attempt left.', category='error')
                    else:
                        flash(f'Incorrect password. You have {attempts_left} attempts.', category='error')
        else:
            flash('Email does not exist.', category='error')

    return render_template("login.html", user=current_user)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', category='error')
        elif len(email) < 4:
            flash('Email must be greater than 3 characters.', category='error')
        elif len(first_name) < 2:
            flash('First name must be greater than 1 character.', category='error')
        elif len(password) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = User(email=email, first_name=first_name, password=generate_password_hash(password, method='scrypt'))
            db.session.add(new_user)
            db.session.commit()
            flash('Account created!', category='success')
            return redirect(url_for('auth.login'))

    return render_template("sign_up.html", user=current_user)
