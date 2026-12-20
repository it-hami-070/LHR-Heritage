-- LHR Heritage database design (SQLite)
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    date_range TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS places (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    period_id INTEGER REFERENCES periods(id) ON DELETE SET NULL,
    construction_date TEXT,
    location TEXT,
    introduction TEXT NOT NULL,
    background TEXT,
    architecture TEXT,
    significance TEXT,
    facts TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    period_id INTEGER REFERENCES periods(id) ON DELETE SET NULL,
    date_label TEXT NOT NULL,
    sort_year INTEGER NOT NULL,
    certainty TEXT NOT NULL DEFAULT 'Documented',
    description TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS oral_histories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    narrator TEXT,
    kind TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    period_id INTEGER REFERENCES periods(id) ON DELETE SET NULL,
    story TEXT NOT NULL,
    publication TEXT,
    recorded_date TEXT,
    location TEXT,
    media_reference TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    filename TEXT NOT NULL UNIQUE,
    gallery_section TEXT NOT NULL,
    description TEXT,
    source_url TEXT,
    author TEXT,
    licence TEXT NOT NULL,
    place_id INTEGER REFERENCES places(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    publisher TEXT NOT NULL,
    url TEXT NOT NULL,
    access_date TEXT
);
-- Remembers which downloaded photos were already added, so deleted ones stay deleted.
CREATE TABLE IF NOT EXISTS imported_photos (
    filename TEXT PRIMARY KEY
);
-- Links one source to one record, and stores the claim it supports.
CREATE TABLE IF NOT EXISTS record_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
    place_id INTEGER REFERENCES places(id) ON DELETE CASCADE,
    event_id INTEGER REFERENCES events(id) ON DELETE CASCADE,
    story_id INTEGER REFERENCES oral_histories(id) ON DELETE CASCADE,
    claim TEXT NOT NULL
);
