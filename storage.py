import sqlite3
import json
from datetime import datetime, timezone
from content import MODULES

# Membuka koneksi SQLite.
def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db

# Membuat tabel jika belum tersedia.
def init(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            payload TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('draft', 'published')),
            sort_order INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_records_kind_status
            ON records(kind, status, sort_order);
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY,
            action TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)
    singles = ','.join(("'" + k + "'" for k, v in MODULES.items() if v[1]))
    db.execute(f'CREATE UNIQUE INDEX IF NOT EXISTS singleton_kind ON records(kind) WHERE kind IN ({singles})')
    db.commit()

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def unpack(r):
    if r is None:
        return None
    record = dict(r)
    record['data'] = json.loads(r['payload'])
    return record

# READ: mengambil daftar record.
def list_records(db, kind=None, published=False):
    where = []
    args = []
    if kind:
        where.append('kind=?')
        args.append(kind)
    if published:
        where.append("status='published'")
    sql = 'SELECT * FROM records'
    if where:
        sql += ' WHERE ' + ' AND '.join(where)
    sql += ' ORDER BY sort_order,id'
    rows = db.execute(sql, args).fetchall()
    records = []
    for row in rows:
        records.append(unpack(row))
    return records

# READ: mengambil satu record berdasarkan jenis dan ID.
def get(db, kind, id, published=False):
    sql = 'SELECT * FROM records WHERE kind=? AND id=?'
    if published:
        sql += " AND status='published'"
    row = db.execute(sql, (kind, id)).fetchone()
    return unpack(row)


# CREATE: memasukkan data baru ke dalam tabel records.
def create_record(db, kind, data, status, order):
    payload = json.dumps(data, ensure_ascii=False)
    cursor = db.execute(
        'INSERT INTO records(kind,payload,status,sort_order,updated_at) VALUES (?,?,?,?,?)',
        (kind, payload, status, order, now())
    )
    return cursor.lastrowid


# UPDATE: mengubah data yang sudah ada berdasarkan ID.
def update_record(db, kind, id, data, status, order):
    payload = json.dumps(data, ensure_ascii=False)
    cursor = db.execute(
        'UPDATE records SET payload=?,status=?,sort_order=?,updated_at=? WHERE kind=? AND id=?',
        (payload, status, order, now(), kind, id)
    )
    if cursor.rowcount == 0:
        raise LookupError(id)


# Form tambah dan edit memakai fungsi save yang sama.
def save(db, kind, data, status, order, id=None):
    # with db: commit otomatis jika berhasil; rollback jika terjadi error.
    with db:
        if id is None:
            id = create_record(db, kind, data, status, order)
            verb = 'Created'
        else:
            update_record(db, kind, id, data, status, order)
            verb = 'Updated'
        message = f"{verb} {MODULES[kind][0]}: {data['title']}"
        db.execute('INSERT INTO activity(action,created_at) VALUES (?,?)', (message, now()))
    return id


# DELETE: menghapus satu record.
def delete(db, kind, id):
    with db:
        record = get(db, kind, id)
        if not record:
            raise LookupError(id)
        db.execute('DELETE FROM records WHERE kind=? AND id=?', (kind, id))
        db.execute('INSERT INTO activity(action,created_at) VALUES (?,?)', (f"Deleted {MODULES[kind][0]}: {record['data']['title']}", now()))
    return record
