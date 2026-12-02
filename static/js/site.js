// 1. LIGHT MODE DAN DARK MODE
const themeButton = document.getElementById('theme-toggle');

function updateThemeButton() {
    if (!themeButton) return;
    const isDark = document.documentElement.dataset.theme === 'dark';
    themeButton.textContent = isDark ? '☀' : '☾';
    themeButton.setAttribute('aria-pressed', String(isDark));
    themeButton.setAttribute('aria-label', isDark ? 'Switch to light theme' : 'Switch to dark theme');
}

if (themeButton) {
    updateThemeButton();
    themeButton.addEventListener('click', function () {
        let newTheme = 'dark';
        if (document.documentElement.dataset.theme === 'dark') {
            newTheme = 'light';
        }
        document.documentElement.dataset.theme = newTheme;
        try {
            localStorage.setItem('portfolio-theme', newTheme);
        } catch (error) {
            // Tema tetap berubah walaupun browser menolak penyimpanan lokal.
        }
        updateThemeButton();
    });
}

// 2. MENU MOBILE (dipakai di website dan dashboard)
function setupMenu(buttonId, menuId) {
    const button = document.getElementById(buttonId);
    const menu = document.getElementById(menuId);
    if (!button || !menu) return;

    function closeMenu() {
        menu.classList.remove('open');
        button.setAttribute('aria-expanded', 'false');
    }

    button.addEventListener('click', function () {
        menu.classList.toggle('open');
        button.setAttribute('aria-expanded', String(menu.classList.contains('open')));
    });
    for (const link of menu.querySelectorAll('a')) {
        link.addEventListener('click', closeMenu);
    }
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') closeMenu();
    });
}
setupMenu('menu-toggle', 'menu');
setupMenu('admin-menu-toggle', 'admin-sidebar');

// 3. PENCARIAN DAN FILTER PROJECT
const search = document.getElementById('project-search');
const category = document.getElementById('project-category');
const cards = document.querySelectorAll('#project-grid .record');

function filterProjects() {
    const keyword = search.value.trim().toLowerCase();
    const selectedCategory = category.value;
    let visibleCount = 0;

    for (const card of cards) {
        const matchesSearch = card.dataset.search.toLowerCase().includes(keyword);
        const matchesCategory = selectedCategory === '' || card.dataset.category === selectedCategory;
        const shouldShow = matchesSearch && matchesCategory;
        card.hidden = !shouldShow;
        if (shouldShow) visibleCount++;
    }
    const emptyMessage = document.getElementById('no-projects');
    if (emptyMessage) emptyMessage.hidden = visibleCount !== 0;
}
if (search && category) {
    search.addEventListener('input', filterProjects);
    category.addEventListener('change', filterProjects);
}

// 4. MODAL PREVIEW PROJECT
const dialog = document.getElementById('project-dialog');
let lastPreviewButton = null;
for (const button of document.querySelectorAll('.preview-btn')) {
    if (!dialog || !dialog.showModal) {
        button.hidden = true;
        continue;
    }
    button.addEventListener('click', function () {
        lastPreviewButton = button;
        document.getElementById('preview-title').textContent = button.dataset.title;
        document.getElementById('preview-body').textContent = button.dataset.body;
        document.getElementById('preview-link').href = button.dataset.url;
        dialog.showModal();
    });
}
if (dialog) {
    document.getElementById('close-preview').addEventListener('click', function () {
        dialog.close();
    });
    dialog.addEventListener('click', function (event) {
        const area = dialog.getBoundingClientRect();
        const outside = event.clientX < area.left || event.clientX > area.right ||
            event.clientY < area.top || event.clientY > area.bottom;
        if (event.target === dialog && outside) dialog.close();
    });
    dialog.addEventListener('close', function () {
        if (lastPreviewButton) lastPreviewButton.focus();
    });
}

// 5. SALIN EMAIL DAN TAMPILKAN NOTIFIKASI
let toastTimer;
function showMessage(message) {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
        toast.hidden = true;
    }, 2800);
}
for (const button of document.querySelectorAll('[data-copy]')) {
    button.addEventListener('click', async function () {
        try {
            await navigator.clipboard.writeText(button.dataset.copy);
            showMessage('Email copied!');
        } catch (error) {
            showMessage('Could not copy. Use the email link instead.');
        }
    });
}

// 6. CETAK CV DAN KONFIRMASI HAPUS
const printButton = document.getElementById('print-cv');
if (printButton) {
    printButton.addEventListener('click', function () {
        window.print();
    });
}
for (const form of document.querySelectorAll('.delete-form')) {
    form.addEventListener('submit', function (event) {
        const confirmed = window.confirm('Delete “' + form.dataset.name + '”? This cannot be undone.');
        if (!confirmed) event.preventDefault();
    });
}

// 7. ANIMASI KETIKA SECTION MASUK KE LAYAR
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if ('IntersectionObserver' in window && !reduceMotion) {
    const observer = new IntersectionObserver(function (entries) {
        for (const entry of entries) {
            if (entry.isIntersecting) {
                entry.target.classList.add('reveal');
                observer.unobserve(entry.target);
            }
        }
    }, { threshold: 0.1 });
    for (const section of document.querySelectorAll('.section')) {
        observer.observe(section);
    }
}

// 8. TRANSISI ZOOM ANTAR HALAMAN PUBLIK
// Home adalah lobi utama. Ke halaman lain = zoom in. Ke Home = zoom out.
// Link tetap menggunakan URL Flask asli, bukan SPA atau game engine.
const publicPaths = ['/', '/work', '/skills', '/about', '/journey', '/achievements', '/contact', '/cv'];
const mainContent = document.getElementById('main');
const root = document.documentElement;
let navigating = false;
let navigationTimer;

// Durasi penutup harus sama dengan animasi CSS (450 ms).
const exitDuration = 450;
const loadingHold = 400; // Beri waktu membaca nama halaman tujuan.

// Ikon yang sudah dipakai pada desain website, bukan aset tambahan dari luar.
const pageLoader = document.getElementById('page-loader');
const loadingPages = {
    '/': ['Home', 'click.png'],
    '/work': ['Work', 'work.png'],
    '/skills': ['Skills', 'skills.png'],
    '/about': ['About', 'me.png'],
    '/journey': ['Journey', 'journey.png'],
    '/achievements': ['Achievements', 'achievements.png'],
    '/contact': ['Contact', 'contact.svg'],
    '/cv': ['Curriculum Vitae', 'cv.svg']
};

// Ubah ikon dan teks sebelum overlay mulai menutup halaman.
function showLoadingPage(path) {
    if (!pageLoader) return;
    let page = loadingPages[path];
    if (!page) {
        page = ['Project Detail', 'work.png'];
    }
    document.getElementById('loader-title').textContent = page[0];
    document.getElementById('loader-icon').src = pageLoader.dataset.art + page[1];
}


function isPublicPage(path) {
    return typeof path === 'string' && (publicPaths.includes(path) || /^\/projects\/\d+$/.test(path));
}

function zoomDirection(path) {
    if (path === '/') return 'out';
    return 'in';
}

function resetZoom() {
    delete root.dataset.zoom;
    if (mainContent) mainContent.style.removeProperty('--zoom-origin');
    navigating = false;
    clearTimeout(navigationTimer);
}

function rememberPage() {
    try {
        sessionStorage.setItem('last-page', location.pathname);
    } catch (error) {
        // Navigasi normal tetap bisa dipakai.
    }
}

function animateHistoryReturn() {
    try {
        const previousPath = sessionStorage.getItem('last-page');
        if (!reduceMotion && isPublicPage(previousPath) && previousPath !== location.pathname) {
            showLoadingPage(location.pathname);
            root.dataset.zoom = 'enter-' + zoomDirection(location.pathname);
        }
    } catch (error) {
        // Tombol Back tetap berfungsi tanpa animasi.
    }
}

if (mainContent && isPublicPage(location.pathname)) {
    // Saat Back/Forward memuat ulang dokumen (bukan dari cache).
    const navigation = performance.getEntriesByType('navigation')[0];
    if (navigation && navigation.type === 'back_forward' && !root.dataset.zoom) {
        animateHistoryReturn();
    }
    rememberPage();

    // Hapus class setelah animasi masuk agar konten normal kembali.
    mainContent.addEventListener('animationend', function (event) {
        if (event.target === mainContent && (event.animationName === 'zoom-in-enter' || event.animationName === 'zoom-out-enter')) {
            resetZoom();
        }
    });

    document.addEventListener('click', function (event) {
        const link = event.target.closest('a[href]');
        if (!link || event.defaultPrevented || event.button !== 0) return;
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        if (link.target || link.hasAttribute('download')) return;

        const destination = new URL(link.href, location.href);
        if (destination.origin !== location.origin) return;
        if (!isPublicPage(destination.pathname)) return;
        if (destination.pathname === location.pathname || destination.hash) return;
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

        if (navigating) {
            event.preventDefault();
            return;
        }

        const direction = zoomDirection(destination.pathname);
        // Simpan arah dan URL tujuan untuk animasi masuk di halaman baru.
        try {
            sessionStorage.setItem('page-zoom', JSON.stringify({
                path: destination.pathname,
                direction: direction
            }));
        } catch (error) {
            return; // Jika penyimpanan gagal, biarkan link berjalan biasa.
        }

        event.preventDefault();
        navigating = true;
        // Titik zoom mengikuti bagian konten yang sedang terlihat.
        const center = window.innerHeight / 2 - mainContent.getBoundingClientRect().top;
        mainContent.style.setProperty('--zoom-origin', center + 'px');
        showLoadingPage(destination.pathname);
        root.dataset.zoom = 'leave-' + direction;

        navigationTimer = setTimeout(function () {
            window.location.assign(destination.href);
        }, exitDuration + loadingHold);
    });

    // Back/Forward dapat mengembalikan dokumen dari cache browser.
    window.addEventListener('pageshow', function (event) {
        if (event.persisted) {
            resetZoom();
            animateHistoryReturn();
            rememberPage();
        }
    });
} else {
    // Halaman admin tidak memakai transisi publik.
    rememberPage();
}

// Kompatibilitas tautan lama seperti /#projects dari versi 2.
if (location.pathname === '/') {
    const oldSections = {'#projects': '/work', '#skills': '/skills', '#about': '/about', '#education': '/journey', '#experience': '/journey', '#achievements': '/achievements', '#contact': '/contact'};
    if (oldSections[location.hash]) {
        window.location.replace(oldSections[location.hash]);
    }
}
