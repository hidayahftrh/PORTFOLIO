"""Run after installing requirements. These exercise real Flask routes."""
import tempfile, unittest
from pathlib import Path
try:
    from app import create_app
    from werkzeug.security import generate_password_hash
except ModuleNotFoundError as exc:
    if exc.name not in ('flask', 'werkzeug'):
        raise
    create_app = None
import storage

@unittest.skipIf(create_app is None, 'Flask not installed')
class FlaskTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.app = create_app({'TESTING': True, 'SECRET_KEY': 'test-key', 'DATABASE': str(root / 'test.db'), 'UPLOAD_DIR': str(root / 'uploads')})
        self.client = self.app.test_client()
        db = storage.connect(root / 'test.db')
        db.execute('INSERT INTO users(username,password_hash) VALUES (?,?)', ('admin', generate_password_hash('testpassword')))
        db.commit()
        db.close()

    def tearDown(self):
        self.tmp.cleanup()

    def login(self):
        self.client.get('/admin/login')
        with self.client.session_transaction() as s:
            token = s['csrf']
        self.assertEqual(self.client.post('/admin/login', data={'username': 'admin', 'password': 'testpassword', 'csrf_token': token}).status_code, 302)
        return self.client.get('/api/admin/csrf').json['csrf_token']

    def test_public_routes(self):
        for route in ['/', '/work', '/skills', '/about', '/journey', '/achievements', '/contact', '/cv', '/admin/login']:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 200)
        for route in ['/map', '/memories', '/world/home', '/world/academy', '/world/tech', '/world/city', '/world/workshop', '/world/hall', '/world/horizon']:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 301)

    def test_admin_navbar(self):
        page = self.client.get('/')
        self.assertIn(b'class="button yellow nav-admin"', page.data)
        self.assertIn(b'href="/admin">Admin</a>', page.data)
        self.assertEqual(self.client.get('/admin').status_code, 302)

    def test_auth_and_csrf(self):
        self.assertEqual(self.client.get('/admin').status_code, 302)
        self.assertEqual(self.client.get('/api/admin/projects').status_code, 401)
        self.login()
        self.assertEqual(self.client.post('/api/admin/projects', json={}).status_code, 403)

    def test_api_crud(self):
        token = self.login()
        h = {'X-CSRF-Token': token}
        url = '/api/admin/projects'
        self.assertEqual(self.client.post(url, json={}, headers=h).status_code, 422)
        p = {'title': 'Project A', 'category': 'Web', 'body': 'A sample project', 'status': 'draft'}
        response = self.client.post(url, json=p, headers=h)
        self.assertEqual(response.status_code, 201)
        id = response.json['id']
        self.assertEqual(self.client.get('/api/projects').json, [])
        self.assertEqual(self.client.get(f'/projects/{id}').status_code, 404)
        p.update(title='Updated', status='published')
        self.assertEqual(self.client.put(f'{url}/{id}', json=p, headers=h).status_code, 200)
        self.assertEqual(self.client.get('/api/projects').json[0]['title'], 'Updated')
        self.assertEqual(self.client.get(f'/projects/{id}').status_code, 200)
        self.assertEqual(self.client.delete(f'{url}/{id}', headers=h).status_code, 204)
        self.assertEqual(self.client.get(f'/projects/{id}').status_code, 404)

    def test_admin_html(self):
        token = self.login()
        self.assertEqual(self.client.get('/admin').status_code, 200)
        self.assertEqual(self.client.get('/admin/skills/new').status_code, 200)
        self.assertEqual(self.client.post('/admin/skills/new', data={'csrf_token': token, 'title': '', 'category': 'Web'}).status_code, 422)
        self.assertEqual(self.client.post('/admin/skills/new', data={'csrf_token': token, 'title': 'Python', 'category': 'Programming', 'status': 'published'}).status_code, 302)
        self.assertIn(b'Python', self.client.get('/skills').data)

    def test_separate_pages(self):
        self.assertIn(b'href="/work"', self.client.get('/').data)
        self.assertNotIn(b'id="projects"', self.client.get('/').data)
        self.assertIn(b'id="projects"', self.client.get('/work').data)
        self.assertIn(b'id="skills"', self.client.get('/skills').data)
