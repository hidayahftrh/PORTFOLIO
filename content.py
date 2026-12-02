"""Portfolio schema and independent validation (shared by HTML and JSON API)."""
from datetime import date
from urllib.parse import urlsplit
import re

def f(name, label, kind='text', required=False, options=(), limit=160):
    return dict(name=name, label=label, kind=kind, required=required, options=options, limit=limit)
# Fungsi pembantu agar daftar field tidak perlu ditulis berulang kali.
def T(name, label, required=False):
    return f(name, label, required=required)

def B(name, label, required=False):
    return f(name, label, 'textarea', required, limit=6000)

def U(name, label):
    return f(name, label, 'url', limit=1000)

def D(name, label):
    return f(name, label, 'date')

def S(name, label, options):
    return f(name, label, 'select', options=options)

IMG = f('image', 'Image', 'image')
# Nama modul, apakah hanya boleh satu record, dan daftar field.
MODULES = {
    'profile': ('Profile', True, [
        T('title', 'Full name', True),
        T('subtitle', 'Professional headline', True),
        B('body', 'Introduction'),
        T('location', 'General location'),
        T('availability', 'Availability'),
        T('focus', 'Main focus / specialty'),
        T('quote', 'Personal motto'),
        IMG,
    ]),
    'about': ('About Me', True, [
        T('title', 'Heading', True),
        B('body', 'About me', True),
        B('interests', 'Interests & hobbies'),
        B('learning', 'Currently learning'),
        B('goals', 'Personal goals'),
        IMG,
    ]),
    'education': ('Education', False, [
        T('title', 'Institution', True),
        T('subtitle', 'Degree / program', True),
        D('start', 'Start date'),
        D('end', 'End date'),
        B('body', 'Description'),
        IMG,
    ]),
    'skills': ('Skills', False, [
        T('title', 'Skill name', True),
        T('category', 'Category', True),
        S('level', 'Level', ('Learning', 'Familiar', 'Comfortable', 'Proficient')),
        B('body', 'Description'),
        U('url', 'Evidence / project URL'),
        IMG,
    ]),
    'organization': ('Organization', False, [
        T('title', 'Organization', True),
        T('subtitle', 'Role', True),
        D('start', 'Start date'),
        D('end', 'End date'),
        B('body', 'Description / contributions'),
        IMG,
    ]),
    'experience': ('Work Experience', False, [
        T('title', 'Company', True),
        T('subtitle', 'Role', True),
        D('start', 'Start date'),
        D('end', 'End date'),
        B('body', 'Description / contributions'),
        IMG,
    ]),
    'projects': ('Projects', False, [
        T('title', 'Project name', True),
        T('category', 'Category', True),
        B('body', 'Short description', True),
        T('stack', 'Technology stack'),
        T('year', 'Year'),
        S('progress', 'Development status', ('Planning', 'In progress', 'Completed')),
        B('problem', 'Problem & objectives'),
        B('solution', 'Process & solution'),
        B('contribution', 'My contribution'),
        B('results', 'Results'),
        U('github', 'GitHub URL'),
        U('url', 'Live demo URL'),
        IMG,
    ]),
    'certifications': ('Certifications', False, [
        T('title', 'Certificate name', True),
        T('subtitle', 'Issuer', True),
        D('start', 'Issue date'),
        D('end', 'Expiration date'),
        T('credential', 'Public credential ID'),
        U('url', 'Verification URL'),
        B('body', 'Description'),
        IMG,
    ]),
    'achievements': ('Achievements', False, [
        T('title', 'Achievement', True),
        T('subtitle', 'Organizer / award', True),
        D('start', 'Award date'),
        B('body', 'Description'),
        U('url', 'Evidence URL'),
        IMG,
    ]),
    'contact': ('Contact', True, [
        T('title', 'Contact heading', True),
        f('email', 'Professional email', 'email'),
        B('body', 'Closing statement'),
        B('goals', 'Future goals'),
    ]),
    'social': ('Social Links', False, [
        T('title', 'Platform', True),
        f('url', 'Public profile URL', 'url', True, limit=1000),
    ]),
    'settings': ('Website Settings', True, [
        T('title', 'Website name', True),
        T('subtitle', 'Tagline'),
        T('greeting', 'Hero eyebrow / greeting'),
        T('farewell', 'Footer message'),
    ]),
}


# Cek input dari form dan API sebelum disimpan ke database.
def validate(kind, raw):
    data, errors = ({}, {})
    for field in MODULES[kind][2]:
        n = field['name']
        typ = field['kind']
        if typ == 'image':
            continue
        value = raw.get(n, '')
        if not isinstance(value, str):
            errors[n] = 'Must be text.'
            continue
        v = value.strip()
        data[n] = v
        if field['required'] and (not v):
            errors[n] = 'This field is required.'
        elif len(v) > field['limit']:
            errors[n] = f"Maximum {field['limit']} characters."
        elif v and typ == 'url':
            try:
                p = urlsplit(v)
                if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password or any((c.isspace() for c in v)):
                    raise ValueError()
                _ = p.port
            except ValueError:
                errors[n] = 'Enter a valid HTTP(S) URL.'
        elif v and typ == 'email' and (not re.fullmatch('[^\\s@]+@[^\\s@]+\\.[^\\s@]+', v)):
            errors[n] = 'Enter a valid email.'
        elif v and typ == 'date':
            try:
                date.fromisoformat(v)
            except ValueError:
                errors[n] = 'Enter a valid date.'
        elif v and typ == 'select' and (v not in field['options']):
            errors[n] = 'Choose a valid option.'
        elif n == 'year' and v and (not re.fullmatch('\\d{4}', v) or not 1900 <= int(v) <= 2100):
            errors[n] = 'Enter a four-digit year (1900–2100).'
    if data.get('start') and data.get('end') and ('start' not in errors) and ('end' not in errors) and (data['end'] < data['start']):
        errors['end'] = 'End date cannot be before start date.'
    status = raw.get('status', 'draft')
    if status not in ('draft', 'published'):
        errors['status'] = 'Choose Draft or Published.'
    try:
        order = int(raw.get('sort_order', 0))
        if not 0 <= order <= 9999:
            raise ValueError()
    except (ValueError, TypeError, AssertionError):
        order = 0
        errors['sort_order'] = 'Enter an integer from 0 to 9999.'
    return (data, status, order, errors)
