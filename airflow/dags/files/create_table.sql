CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    title TEXT UNIQUE,
    author_name TEXT,
    first_publish_year INT
);
