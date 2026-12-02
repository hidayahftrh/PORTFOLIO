import tempfile, unittest, sqlite3
from pathlib import Path
from PIL import Image
from content import MODULES, validate
import storage

class CoreTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = storage.connect(Path(self.tmp.name) / 'test.db')
        storage.init(self.db)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def valid_data(self, k):
        return {f['name']: 'https://example.org' if f['kind'] == 'url' else 'Sample' for f in MODULES[k][2] if f['required']} | {'status': 'published'}

    def test_all_modules_crud(self):
        for k in MODULES:
            with self.subTest(kind=k):
                d, s, o, e = validate(k, self.valid_data(k))
                self.assertFalse(e)
                id = storage.save(self.db, k, d, s, o)
                self.assertEqual(storage.get(self.db, k, id)['data'], d)
                self.assertEqual(len(storage.list_records(self.db, k, True)), 1)
                d['title'] = 'Updated'
                storage.save(self.db, k, d, 'draft', 2, id)
                self.assertEqual(storage.get(self.db, k, id)['data']['title'], 'Updated')
                self.assertEqual(storage.list_records(self.db, k, True), [])
                storage.delete(self.db, k, id)
                self.assertIsNone(storage.get(self.db, k, id))

    def test_invalid_input(self):
        for k in MODULES:
            self.assertTrue(validate(k, {})[3])
        errors = validate('projects', {'title': ' ', 'category': 'Web', 'body': 'Example', 'github': 'javascript:alert(1)', 'year': '0000', 'status': 'bad', 'sort_order': '-1'})[3]
        self.assertTrue({'title', 'github', 'year', 'status', 'sort_order'} <= errors.keys())

    def test_date_range(self):
        self.assertIn('end', validate('education', {'title': 'Uni', 'subtitle': 'S1', 'start': '2026-01-02', 'end': '2025-01-01'})[3])

    def test_bad_date(self):
        self.assertIn('start', validate('education', {'title': 'Uni', 'subtitle': 'S1', 'start': '2026-02-30'})[3])

    def test_singleton_constraint(self):
        d, s, o, e = validate('profile', self.valid_data('profile'))
        storage.save(self.db, 'profile', d, s, o)
        with self.assertRaises(sqlite3.IntegrityError):
            storage.save(self.db, 'profile', d, s, o)

    def test_ordering(self):
        a = storage.save(self.db, 'skills', {'title': 'A'}, 'published', 3)
        b = storage.save(self.db, 'skills', {'title': 'B'}, 'published', 1)
        self.assertEqual([r['id'] for r in storage.list_records(self.db, 'skills')], [b, a])

    def test_sql_parameterization(self):
        id = storage.save(self.db, 'skills', {'title': "x'); DROP TABLE records;--"}, 'draft', 0)
        self.assertIsNotNone(storage.get(self.db, 'skills', id))

    def test_persistence(self):
        id = storage.save(self.db, 'skills', {'title': 'Python'}, 'published', 0)
        other = storage.connect(Path(self.tmp.name) / 'test.db')
        self.assertEqual(storage.get(other, 'skills', id)['data']['title'], 'Python')
        other.close()

    def test_comic_assets(self):
        import xml.etree.ElementTree as ET
        root = Path(__file__).resolve().parents[1] / 'static' / 'art'
        for name in ('profile.png', 'click.png', 'work.png', 'skills.png', 'me.png', 'journey.png', 'achievements.png', 'contact.svg'):
            self.assertTrue(ET.parse(root / name).getroot().tag.endswith('svg'))

    def test_profile_new_fields(self):
        d, s, o, e = validate('profile', {'title': 'Sample', 'subtitle': 'Student', 'focus': 'Web', 'quote': 'Keep learning', 'status': 'published'})
        self.assertFalse(e)
        self.assertEqual(d['focus'], 'Web')
        self.assertEqual(d['quote'], 'Keep learning')
if __name__ == '__main__':
    unittest.main()
