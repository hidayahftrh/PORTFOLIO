"""Flask application: public portfolio, authenticated admin and REST API."""
import os
import secrets
import sqlite3
import hmac
import uuid
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, g, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image, ImageOps, UnidentifiedImageError
import click
import storage
from content import MODULES, validate

def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    secret_file = Path(app.instance_path) / 'secret.key'
    secret = os.environ.get('SECRET_KEY')
    if not secret:
        if not secret_file.exists():
            secret_file.write_text(secrets.token_hex(32))
        secret = secret_file.read_text().strip()
    app.config.update(
        SECRET_KEY=secret,
        DATABASE=str(Path(app.instance_path) / 'portfolio.sqlite3'),
        UPLOAD_DIR=str(Path(app.instance_path) / 'uploads'),
        MAX_CONTENT_LENGTH=110 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE') == '1'
    )
    if config:
        app.config.update(config)
    Path(app.config['UPLOAD_DIR']).mkdir(parents=True, exist_ok=True)

    # Koneksi database untuk satu request.
    def db():
        if 'db' not in g:
            g.db = storage.connect(app.config['DATABASE'])
        return g.db

    @app.teardown_appcontext
    def close(_):
        if 'db' in g:
            g.db.close()
    with app.app_context():
        storage.init(db())

    # Token CSRF mencegah pengiriman form dari situs lain.
    def csrf():
        if 'csrf' not in session:
            session['csrf'] = secrets.token_hex(32)
        return session['csrf']

    @app.before_request
    def protect():
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token', '')
            if not session.get('csrf') or not hmac.compare_digest(session['csrf'], token):
                if request.path.startswith('/api/'):
                    return (jsonify(error='Invalid CSRF token'), 403)
                abort(403)

    # Decorator: cek login sebelum membuka halaman admin.
    def auth(fn):

        @wraps(fn)
        def inner(*args, **kwargs):
            if not session.get('user_id') or not db().execute('SELECT 1 FROM users WHERE id=?', (session['user_id'],)).fetchone():
                if request.path.startswith('/api/'):
                    return (jsonify(error='Authentication required'), 401)
                return redirect(url_for('login'))
            return fn(*args, **kwargs)
        return inner

    def check_kind(kind):
        if kind not in MODULES:
            abort(404)

    def single(kind):
        rows = storage.list_records(db(), kind, True)
        if rows:
            return rows[0]['data']
        return {}

    @app.context_processor
    def common():
        return dict(modules=MODULES, csrf_token=csrf, brand=single('settings'), profile=single('profile'))

    # Membuat akun admin lewat terminal.
    @app.cli.command('init-admin')
    @click.option('--username', prompt=True)
    @click.password_option()
    def init_admin(username, password):
        username = username.strip()
        if not username or len(username) > 100 or len(password) < 8:
            raise click.ClickException('Username required; password at least 8 characters.')
        with db():
            db().execute('INSERT INTO users(username,password_hash) VALUES (?,?) ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash', (username, generate_password_hash(password)))
        click.echo('Admin account created or updated.')

    # HALAMAN PUBLIK: setiap menu punya URL dan template sendiri.
    def public_page(template):
        groups = {}
        for kind in MODULES:
            groups[kind] = storage.list_records(db(), kind, published=True)
        return render_template(template, groups=groups, about=single('about'), contact=single('contact'))

    @app.get('/')
    def index():
        return public_page('index.html')

    @app.get('/work')
    def work():
        return public_page('work.html')

    @app.get('/skills')
    def skills():
        return public_page('skills.html')

    @app.get('/about')
    def about():
        return public_page('about.html')

    @app.get('/journey')
    def journey():
        return public_page('journey.html')

    @app.get('/achievements')
    def achievements():
        return public_page('achievements.html')

    @app.get('/contact')
    def contact():
        return public_page('contact.html')

    # Tautan dari versi Pixel Universe tetap bisa dibuka.
    @app.get('/map')
    @app.get('/memories')
    def legacy_index():
        return redirect(url_for('index'), 301)

    @app.get('/world/<key>')
    def legacy_world(key):
        pages = {'beginning': 'index', 'home': 'about', 'academy': 'journey',
                 'tech': 'skills', 'city': 'journey', 'workshop': 'work',
                 'hall': 'achievements', 'horizon': 'contact'}
        if key not in pages:
            abort(404)
        return redirect(url_for(pages[key]), 301)

    @app.get('/projects/<int:id>')
    def project(id):
        record = storage.get(db(), 'projects', id, True)
        if not record:
            abort(404)
        return render_template('project.html', record=record)

    @app.get('/cv')
    def cv():
        groups = []
        for kind in MODULES:
            if kind not in ('profile', 'settings'):
                groups.append((kind, storage.list_records(db(), kind, published=True)))
        return render_template('cv.html', groups=groups)

    @app.get('/uploads/<name>')
    def upload(name):
        if not name.endswith('.webp') or len(name) != 37:
            abort(404)
        if not session.get('user_id') and (not any((r['data'].get('image') == name for r in storage.list_records(db(), published=True)))):
            abort(404)
        return send_from_directory(app.config['UPLOAD_DIR'], name)

    # LOGIN DAN LOGOUT
    @app.route('/admin/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            user = db().execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
            if user and check_password_hash(user['password_hash'], password):
                session.clear()
                session['user_id'] = user['id']
                csrf()
                return redirect(url_for('dashboard'))
            flash('Invalid username or password.', 'error')
        return render_template('login.html')

    @app.post('/admin/logout')
    @auth
    def logout():
        session.clear()
        return redirect(url_for('index'))

    # READ: tampilkan dashboard dan daftar data.
    @app.get('/admin')
    @auth
    def dashboard():
        counts = {}
        for kind in MODULES:
            counts[kind] = len(storage.list_records(db(), kind))
        activity = db().execute('SELECT * FROM activity ORDER BY id DESC LIMIT 8').fetchall()
        return render_template('dashboard.html', counts=counts, activity=activity)

    @app.get('/admin/<kind>')
    @auth
    def manage(kind):
        check_kind(kind)
        rows = storage.list_records(db(), kind)
        q = request.args.get('q', '').strip().casefold()
        status = request.args.get('status', '')
        filtered = []
        for record in rows:
            matches_name = not q or q in record['data']['title'].casefold()
            matches_status = not status or record['status'] == status
            if matches_name and matches_status:
                filtered.append(record)
        return render_template('manage.html', kind=kind, rows=filtered, can_add=not MODULES[kind][1] or not rows)

    # Validasi dan simpan gambar unggahan.
    def process_image(file):
        if not file or not file.filename:
            return None
        data = file.read(100 * 1024 * 1024 + 1)
        if len(data) > 100 * 1024 * 1024:
            raise ValueError('Image must be at most 100 MB.')
        import io
        try:
            with Image.open(io.BytesIO(data)) as im:
                if im.format not in ('JPEG', 'PNG', 'WEBP') or im.width * im.height > 16000000:
                    raise ValueError('Use PNG, JPEG or WebP, up to 16 megapixels.')
                im.load()
                im = ImageOps.exif_transpose(im).convert('RGBA')
                im.thumbnail((1600, 1600))
                name = uuid.uuid4().hex + '.webp'
                im.save(Path(app.config['UPLOAD_DIR']) / name, 'WEBP', quality=88)
                return name
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError):
            raise ValueError('Invalid image file.')

    def remove_image(name):
        if name and Path(name).name == name:
            (Path(app.config['UPLOAD_DIR']) / name).unlink(missing_ok=True)

    # CREATE dan UPDATE: form yang sama untuk semua jenis konten.
    @app.route('/admin/<kind>/new', methods=['GET', 'POST'])
    @app.route('/admin/<kind>/<int:id>/edit', methods=['GET', 'POST'])
    @auth
    def edit(kind, id=None):
        # Jika ID kosong, buat data baru. Jika ada ID, edit data lama.
        check_kind(kind)
        old = storage.get(db(), kind, id) if id is not None else None
        if id is not None and (not old):
            abort(404)
        if id is None and MODULES[kind][1] and storage.list_records(db(), kind):
            flash('This module already has a record. Edit it instead.', 'error')
            return redirect(url_for('manage', kind=kind))
        values = {'status': 'draft', 'sort_order': 0}
        if old:
            values = old['data'].copy()
            values['status'] = old['status']
            values['sort_order'] = old['sort_order']
        errors = {}
        if request.method == 'POST':
            values = request.form.to_dict()
            data, status, order, errors = validate(kind, values)
            previous = old['data'].get('image') if old else None
            new = None
            if not errors and any((f['kind'] == 'image' for f in MODULES[kind][2])):
                try:
                    new = process_image(request.files.get('image'))
                except ValueError as exc:
                    errors['image'] = str(exc)
            if not errors:
                if new:
                    data['image'] = new
                elif previous and (not values.get('remove_image')):
                    data['image'] = previous
                try:
                    storage.save(db(), kind, data, status, order, id)
                except sqlite3.IntegrityError:
                    remove_image(new)
                    errors['title'] = 'This module already has a record.'
                else:
                    if previous and previous != data.get('image'):
                        remove_image(previous)
                    flash('Record saved successfully.', 'success')
                    return redirect(url_for('manage', kind=kind))
            if previous:
                values['image'] = previous
        return (render_template('edit.html', kind=kind, values=values, errors=errors, id=id), 422 if errors else 200)

    # DELETE: hapus record berdasarkan jenis dan ID.
    @app.post('/admin/<kind>/<int:id>/delete')
    @auth
    def destroy(kind, id):
        check_kind(kind)
        try:
            r = storage.delete(db(), kind, id)
        except LookupError:
            abort(404)
        remove_image(r['data'].get('image'))
        flash('Record deleted.', 'success')
        return redirect(url_for('manage', kind=kind))

    # REST API: akses data dalam format JSON.
    @app.get('/api/<kind>')
    def api_public(kind):
        check_kind(kind)
        records = storage.list_records(db(), kind, published=True)
        result = []
        for record in records:
            data = record['data'].copy()
            data['id'] = record['id']
            result.append(data)
        return jsonify(result)

    @app.get('/api/admin/csrf')
    @auth
    def api_csrf():
        return jsonify(csrf_token=csrf())

    @app.route('/api/admin/<kind>', methods=['GET', 'POST'])
    @app.route('/api/admin/<kind>/<int:id>', methods=['GET', 'PUT', 'DELETE'])
    @auth
    def api_admin(kind, id=None):
        check_kind(kind)
        old = storage.get(db(), kind, id) if id is not None else None
        if id is not None and (not old):
            return (jsonify(error='Not found'), 404)
        if request.method == 'GET':
            return jsonify(old if id is not None else storage.list_records(db(), kind))
        if request.method == 'DELETE':
            r = storage.delete(db(), kind, id)
            remove_image(r['data'].get('image'))
            return ('', 204)
        raw = request.get_json(silent=True)
        if not isinstance(raw, dict):
            return (jsonify(error='JSON object required'), 400)
        data, status, order, errors = validate(kind, raw)
        if errors:
            return (jsonify(errors=errors), 422)
        if old and old['data'].get('image'):
            data['image'] = old['data']['image']
        try:
            saved = storage.save(db(), kind, data, status, order, id)
        except sqlite3.IntegrityError:
            return (jsonify(error='Singleton record already exists'), 409)
        return (jsonify(storage.get(db(), kind, saved)), 201 if id is None else 200)

    @app.errorhandler(404)
    @app.errorhandler(403)
    @app.errorhandler(413)
    def error(e):
        if request.path.startswith('/api/'):
            return (jsonify(error=e.description), e.code)
        return (render_template('error.html', code=e.code, message={404: 'This page could not be found.', 403: 'You do not have access to this page.', 413: 'The upload is too large.'}[e.code]), e.code)
    return app
if __name__ == '__main__':
    create_app().run()
