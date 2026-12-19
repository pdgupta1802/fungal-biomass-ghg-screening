-- Small FAIR food-impact database (screening level).
-- Rule: never fill a value or uncertainty you do not have. Leave NULL and say why in notes.

CREATE TABLE source (
    source_id     INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    url           TEXT,
    version       TEXT,
    licence       TEXT,          -- verify on the source page before filling
    accessed_on   TEXT,          -- ISO date you downloaded it
    notes         TEXT
);

CREATE TABLE food (
    food_id       INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT,
    is_microbial  INTEGER NOT NULL DEFAULT 0 CHECK (is_microbial IN (0,1)),
    notes         TEXT
);

CREATE TABLE nutrition (
    nutrition_id  INTEGER PRIMARY KEY,
    food_id       INTEGER NOT NULL REFERENCES food(food_id),
    source_id     INTEGER NOT NULL REFERENCES source(source_id),
    nutrient      TEXT NOT NULL,
    value         REAL,
    unit          TEXT NOT NULL,
    per_amount    TEXT NOT NULL  -- e.g. '100 g edible portion'
);

CREATE TABLE lca_record (
    lca_id          INTEGER PRIMARY KEY,
    source_id       INTEGER NOT NULL REFERENCES source(source_id),
    source_name     TEXT NOT NULL,   -- the name exactly as the source writes it
    category        TEXT,
    system_boundary TEXT,            -- e.g. farm gate, retail, cradle-to-gate
    functional_unit TEXT NOT NULL,   -- e.g. '1 kg'
    notes           TEXT
);

CREATE TABLE impact (
    impact_id      INTEGER PRIMARY KEY,
    lca_id         INTEGER NOT NULL REFERENCES lca_record(lca_id),
    indicator      TEXT NOT NULL,    -- e.g. GWP100
    value          REAL,
    unit           TEXT NOT NULL,    -- e.g. kg CO2e
    low            REAL,             -- NULL if the source gives no range
    high           REAL,
    method         TEXT,
    method_version TEXT,
    year           INTEGER,
    uncertainty_note TEXT
);

CREATE TABLE link (
    link_id      INTEGER PRIMARY KEY,
    food_id      INTEGER NOT NULL REFERENCES food(food_id),
    lca_id       INTEGER NOT NULL REFERENCES lca_record(lca_id),
    method       TEXT NOT NULL,      -- 'gold', 'fuzzy', 'tfidf', 'embedding'
    score        REAL,
    is_gold      INTEGER NOT NULL DEFAULT 0 CHECK (is_gold IN (0,1)),
    reviewed     INTEGER NOT NULL DEFAULT 0 CHECK (reviewed IN (0,1))
);

CREATE INDEX idx_link_food ON link(food_id);
CREATE INDEX idx_impact_lca ON impact(lca_id);
