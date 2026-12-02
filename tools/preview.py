"""Offline UI preview. Sample content is fictional; not a running Flask server."""
import sys, shutil
from pathlib import Path
from types import SimpleNamespace
from jinja2 import Environment, FileSystemLoader, select_autoescape
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from content import MODULES

def build(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / 'static', dest / 'static', dirs_exist_ok=True)

    def url_for(endpoint, **kw):
        if endpoint == 'static':
            return './static/' + kw['filename']
        if endpoint == 'manage':
            return './manage-' + kw['kind'] + '.html'
        if endpoint == 'edit':
            return './edit-' + kw['kind'] + '.html'
        if endpoint == 'upload':
            return './static/art/profile.png'
        return './' + {'index': 'index', 'cv': 'cv', 'dashboard': 'dashboard', 'login': 'login', 'logout': 'index', 'destroy': 'dashboard', 'project': 'project', 'work': 'work', 'skills': 'skills', 'about': 'about', 'journey': 'journey', 'achievements': 'achievements', 'contact': 'contact'}.get(endpoint, 'index') + '.html' + ('#' + kw['_anchor'] if kw.get('_anchor') else '')
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=select_autoescape(['html']))
    env.globals.update(url_for=url_for, get_flashed_messages=lambda **kw: [], csrf_token=lambda: 'preview-only')
    groups = {k: [] for k in MODULES}

    def add(k, title, **kw):
        r = {'id': sum(map(len, groups.values())) + 1, 'data': {'title': title, **kw}, 'status': 'published', 'sort_order': 0}
        groups[k].append(r)
        return r
    add('profile', 'Your Name', subtitle='Graphic Designer & Filmmaker.', body='I turn curiosity into code and ideas into meaningful digital experiences.', focus='Web development & UI/UX.', quote='Stay curious. Keep building.')
    add('about', 'A curious mind.', body='This is example content for the visual preview, not an actual biography.', learning='Building cool things.', interests='Design, technology & learning.')
    add('projects', 'Example web application', category='Web development', body='Sample project for demonstrating the layout.', stack='Flask · HTML · CSS', problem='A sample problem statement.', solution='A sample solution.')
    add('projects', 'Example design study', category='UI/UX', body='A sample design case study for layout testing.', stack='Research · Prototyping')
    for skill in ['Python', 'JavaScript', 'HTML & CSS', 'SQL', 'Flask', 'UI/UX']:
        add('skills', skill, category='Learning', level='Learning')
    add('education', 'Example university', subtitle='Informatics', body='Illustrative education record.')
    add('contact', 'Let’s make something cool.', body='Example contact information for layout only.')
    base = dict(modules=MODULES, brand={}, profile=groups['profile'][0]['data'], about=groups['about'][0]['data'], contact=groups['contact'][0]['data'], groups=groups, request=SimpleNamespace(endpoint='dashboard', args={}))

    def render(file, template, **ctx):
        html = env.get_template(template + '.html').render(**base | ctx)
        (dest / (file + '.html')).write_text(html, encoding='utf-8')
    render('index', 'index', request=SimpleNamespace(endpoint='index'))
    for page in ['work', 'skills', 'about', 'journey', 'achievements', 'contact']:
        render(page, page, request=SimpleNamespace(endpoint=page))
        render('empty-' + page, page, groups={k: [] for k in MODULES}, profile={}, about={}, contact={}, request=SimpleNamespace(endpoint=page))
    render('empty', 'index', groups={k: [] for k in MODULES}, profile={}, about={}, contact={})
    render('cv', 'cv', request=SimpleNamespace(endpoint='cv'), groups=[(k, v) for k, v in groups.items() if k not in ('profile', 'settings')])
    render('login', 'login')
    render('dashboard', 'dashboard', counts={k: len(v) for k, v in groups.items()}, activity=[])
    for k in MODULES:
        render('manage-' + k, 'manage', kind=k, rows=groups[k], can_add=True)
        render('edit-' + k, 'edit', kind=k, values={}, errors={}, id=None)
    render('project', 'project', request=SimpleNamespace(endpoint='project'), record=groups['projects'][0])
    render('error', 'error', code=404, message='Page not found.')
    print(f"Rendered {len(list(dest.glob('*.html')))} HTML previews.")
if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'preview')
