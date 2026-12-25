"""
KAZE auth + legal routes (Phase 8 blueprint)
===========================================
Login, signup, logout, OAuth, 2FA challenge, and licence/terms pages.
"""
from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, session
)
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import time
import secrets
import logging
import oauth_login
import psycopg2

from kaze_limiter import limiter

auth_bp = Blueprint("auth", __name__)
logger = logging.getLogger("kaze")


def _bind_helpers():
    """Copy helpers from app into this module's globals once app is loaded."""
    import app as a
    g = globals()
    names = [
        "get_db", "User", "_clean_text", "_clean_email", "_reject",
        "_stamp_licence", "_licence_ok", "_legal_text", "LEGAL_VERSION",
        "_begin_2fa", "_totp_ok", "_needs_2fa", "_backup_take",
        "_complete_local_login", "log_activity", "_oauth_find_or_create", "_log_security_event_async",
    ]
    for name in names:
        if hasattr(a, name):
            g[name] = getattr(a, name)


@auth_bp.record_once
def _on_register(state):
    # Registration time may still be mid-import; bind on first request too.
    try:
        _bind_helpers()
    except Exception:
        pass


@auth_bp.before_app_request
def _ensure_helpers_bound():
    if getattr(_ensure_helpers_bound, "_ok", False):
        return
    try:
        _bind_helpers()
        # Confirm critical helper exists
        if "get_db" in globals() and callable(globals().get("get_db")):
            _ensure_helpers_bound._ok = True
    except Exception:
        pass


@auth_bp.route('/signup', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def signup():
    if request.method == 'POST':
        username, e1 = _clean_text('username', max_len=40, label='username')
        email, e2 = _clean_email('email', required=True)
        password = request.form.get('password') or ''
        if _reject((username, e1), (email, e2)):
            return render_template('signup.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('signup.html')
        hashed = generate_password_hash(password)
        conn = get_db()
        cur = conn.cursor()
        try:
            if request.form.get('accept_terms') != 'on':
                flash('You must accept the licence and terms of service.', 'danger')
                return render_template('signup.html')
            cur.execute('INSERT INTO users (username, email, password) VALUES (%s, %s, %s) RETURNING id',
                        (username, email, hashed))
            created = cur.fetchone() or {}
            new_id = created.get('id')
            if new_id:
                cur.execute(
                    'UPDATE users SET terms_accepted=1, terms_version=%s, terms_accepted_at=%s WHERE id=%s',
                    (LEGAL_VERSION, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), new_id),
                )
            conn.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except psycopg2.IntegrityError:
            conn.rollback()
            flash('Username or email already exists. Try another.', 'danger')
        finally:
            cur.close()
            conn.close()
    return render_template('signup.html')

@auth_bp.route('/licence')
def legal_licence():
    return render_template('legal.html', title='Licence', legal_text=_legal_text('licence'), legal_version=LEGAL_VERSION)

@auth_bp.route('/terms')
def legal_terms():
    return render_template('legal.html', title='Terms of Service', legal_text=_legal_text('terms'), legal_version=LEGAL_VERSION)

@auth_bp.route('/legal/accept', methods=['GET', 'POST'])
@login_required
def legal_accept():
    if request.method == 'POST':
        if request.form.get('accept_terms') != 'on':
            flash('Tick the box to accept the licence and terms.', 'danger')
            return render_template('legal_accept.html', legal_version=LEGAL_VERSION, legal_text=_legal_text('licence'))
        _stamp_licence(current_user.db_id)
        flash('Licence and terms accepted (version {}).'.format(LEGAL_VERSION), 'success')
        return redirect(url_for('dashboard'))
    return render_template('legal_accept.html', legal_version=LEGAL_VERSION, legal_text=_legal_text('licence'))

@auth_bp.route('/login/<provider>')
def oauth_start(provider):
    from flask import session
    provider = (provider or '').strip().lower()
    if provider not in oauth_login.PROVIDERS:
        flash('That sign-in method is not supported.', 'danger')
        return redirect(url_for('auth.login'))
    if not oauth_login.ready(provider):
        flash('{} sign-in is not configured yet.'.format(oauth_login.PROVIDERS[provider]['label']), 'danger')
        return redirect(url_for('auth.login'))
    state = secrets.token_urlsafe(24)
    verifier = challenge = None
    if oauth_login.PROVIDERS[provider].get('pkce'):
        verifier, challenge = oauth_login.make_pkce()
    session['oauth_state'] = state
    session['oauth_provider'] = provider
    session['oauth_verifier'] = verifier or ''
    redirect_uri = url_for('auth.oauth_callback', provider=provider, _external=True)
    dest = oauth_login.authorize_url(provider, redirect_uri, state, challenge)
    if not dest:
        flash('Could not start {} sign-in.'.format(oauth_login.PROVIDERS[provider]['label']), 'danger')
        return redirect(url_for('auth.login'))
    return redirect(dest)

@auth_bp.route('/auth/callback/<provider>')
def oauth_callback(provider):
    from flask import session
    provider = (provider or '').strip().lower()
    if provider not in oauth_login.PROVIDERS:
        flash('That sign-in method is not supported.', 'danger')
        return redirect(url_for('auth.login'))
    if request.args.get('error'):
        flash('{} sign-in was cancelled or refused.'.format(oauth_login.PROVIDERS[provider]['label']), 'info')
        return redirect(url_for('auth.login'))
    if (request.args.get('state') or '') != (session.get('oauth_state') or '') or session.get('oauth_provider') != provider:
        flash('Sign-in state did not match. Try again.', 'danger')
        return redirect(url_for('auth.login'))
    code = (request.args.get('code') or '').strip()
    if not code:
        flash('No authorisation code came back.', 'danger')
        return redirect(url_for('auth.login'))
    redirect_uri = url_for('auth.oauth_callback', provider=provider, _external=True)
    token, err = oauth_login.exchange_code(provider, code, redirect_uri, session.get('oauth_verifier') or None)
    session.pop('oauth_state', None)
    session.pop('oauth_verifier', None)
    if err or not token:
        flash(err or 'Could not finish sign-in.', 'danger')
        return redirect(url_for('auth.login'))
    profile, err = oauth_login.fetch_profile(provider, token.get('access_token') or '')
    if err or not profile:
        flash(err or 'Could not read the provider profile.', 'danger')
        return redirect(url_for('auth.login'))
    try:
        user, created = _oauth_find_or_create(provider, profile)
    except Exception as exc:
        logger.exception('oauth user error: %s', exc)
        flash('Could not open a KAZE login from that account.', 'danger')
        return redirect(url_for('auth.login'))
    if created:
        flash('Welcome. Your {} account is linked to KAZE.'.format(oauth_login.PROVIDERS[provider]['label']), 'success')
    else:
        flash('Signed in with {}.'.format(oauth_login.PROVIDERS[provider]['label']), 'success')
    if _needs_2fa(user):
        return _begin_2fa(user)
    return _complete_local_login(user)

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute", methods=["POST"])  # Brute-force: POST only
def login():
    if request.method == 'POST':
        login_input = (request.form.get('login_input') or '').strip()
        password = request.form.get('password') or ''
        user = None
        if login_input and password:
            try:
                conn = get_db()
                cur = conn.cursor()
                cur.execute('SELECT * FROM users WHERE username = %s OR email = %s', (login_input, login_input))
                user = cur.fetchone()
                cur.close(); conn.close()
            except Exception as exc:
                logger.exception('Login DB error: %s', exc)
                flash('KAZE could not reach the database. Try again in a moment.', 'danger')
                return render_template('login.html')
        if user and check_password_hash(user['password'], password):
            if _needs_2fa(user):
                return _begin_2fa(user)
            return _complete_local_login(user)
        try:
            _log_security_event_async(
                ip=request.remote_addr or 'unknown',
                endpoint='/login',
                event_type='failed_login',
                details='input=%s' % (login_input[:40] or 'empty')
            )
        except Exception:
            pass
        flash('Invalid credentials', 'danger')
    return render_template('login.html')

@auth_bp.route('/login/2fa', methods=['GET', 'POST'])
def login_2fa():
    uid = session.get('pre_2fa_id')
    exp = float(session.get('pre_2fa_exp') or 0)
    if not uid or exp < time.time():
        session.pop('pre_2fa_id', None)
        flash('The sign-in check expired. Log in again.', 'info')
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        code = (request.form.get('code') or '').strip()
        conn = get_db(); cur = conn.cursor()
        cur.execute('SELECT * FROM users WHERE id=%s', (uid,))
        user = cur.fetchone()
        if not user or not _needs_2fa(user):
            cur.close(); conn.close()
            session.pop('pre_2fa_id', None)
            flash('Two-factor is not on for that account.', 'danger')
            return redirect(url_for('auth.login'))
        ok = _totp_ok(user.get('totp_secret'), code)
        if not ok:
            ok, left = _backup_take(user.get('totp_backup') or '', code)
            if ok:
                cur.execute('UPDATE users SET totp_backup=%s WHERE id=%s', (left, uid))
                conn.commit()
        cur.close(); conn.close()
        if not ok:
            flash('That code is not valid.', 'danger')
            return render_template('login_2fa.html')
        session.pop('pre_2fa_id', None)
        session.pop('pre_2fa_exp', None)
        return _complete_local_login(user)
    return render_template('login_2fa.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

