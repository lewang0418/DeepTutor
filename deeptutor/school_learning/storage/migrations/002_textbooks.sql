-- A book belongs to the learner, including when a second guardian manages it.
CREATE TABLE school_books (
    book_id TEXT PRIMARY KEY,
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    edition TEXT NOT NULL,
    grade INTEGER NOT NULL CHECK(grade = 4),
    subject TEXT NOT NULL CHECK(subject = 'mathematics'),
    expected TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    UNIQUE (book_id, student_id)
);
CREATE INDEX school_books_shelf ON school_books(student_id, created_at);

-- A stable item key covers the upload and all of its worker attempts.
CREATE TABLE school_imports (
    import_id TEXT PRIMARY KEY,
    book_id TEXT NOT NULL REFERENCES school_books(book_id) ON DELETE CASCADE,
    parent_id TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    item_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK(position >= 0),
    batch_order INTEGER NOT NULL,
    file_type TEXT NOT NULL CHECK(file_type IN ('image','pdf')),
    checksum TEXT NOT NULL,
    replace_id TEXT,
    replace_revision INTEGER,
    status TEXT NOT NULL CHECK(status IN ('queued','working','retry','review','failed','cancelled','reconcile')),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
    owner TEXT,
    lease_until TEXT,
    next_attempt TEXT,
    dispatching INTEGER NOT NULL DEFAULT 0,
    local_only INTEGER NOT NULL DEFAULT 0,
    error TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (book_id,batch_id,item_id),
    UNIQUE (book_id,batch_id,position),
    UNIQUE (book_id,import_id)
);
CREATE INDEX school_imports_order ON school_imports(book_id, batch_order, position);

-- Printed references are independent of immutable physical locators. A retake
-- changes the current image and revision but preserves the item's shelf order.
CREATE TABLE school_pages (
    page_id TEXT PRIMARY KEY,
    book_id TEXT NOT NULL REFERENCES school_books(book_id) ON DELETE CASCADE,
    import_id TEXT NOT NULL,
    locator INTEGER NOT NULL CHECK(locator > 0),
    batch_order INTEGER NOT NULL,
    position INTEGER NOT NULL,
    checksum TEXT NOT NULL,
    image_key TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK(revision > 0),
    first_pass TEXT NOT NULL,
    content TEXT NOT NULL,
    verified INTEGER NOT NULL DEFAULT 0,
    discarded INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    FOREIGN KEY(book_id,import_id) REFERENCES school_imports(book_id,import_id) ON DELETE CASCADE,
    UNIQUE(import_id,locator)
);
CREATE INDEX school_pages_order ON school_pages(book_id, batch_order,position,locator);

-- Retakes may replace just one image of a multi-page import.
CREATE TABLE school_superseded_images (
    student_id TEXT NOT NULL REFERENCES school_students(student_id) ON DELETE CASCADE,
    image_key TEXT PRIMARY KEY,
    replaced_at TEXT NOT NULL
);
