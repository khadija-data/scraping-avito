-- =========================
-- CREATE SCHEMAS
-- =========================
CREATE SCHEMA IF NOT EXISTS bi_schema;
CREATE SCHEMA IF NOT EXISTS ml_schema;

-- =========================
-- DIM LOCALISATION
-- =========================
CREATE TABLE IF NOT EXISTS bi_schema.dim_localisation (
    id SERIAL PRIMARY KEY,
    ville TEXT,
    quartier TEXT
);

-- =========================
-- DIM CARACTERISTIQUES
-- =========================
CREATE TABLE IF NOT EXISTS bi_schema.dim_caracteristiques (
    id SERIAL PRIMARY KEY,
    surface_m2 FLOAT,
    chambres INT,
    salles_de_bain INT,
    etage INT,
    est_neuf BOOLEAN
);

-- =========================
-- FACT TABLE
-- =========================
CREATE TABLE IF NOT EXISTS bi_schema.fact_annonce (
    id SERIAL PRIMARY KEY,
    prix FLOAT,
    prix_par_m2 FLOAT,
    age_bien INT,
    categorie_prix TEXT,
    categorie_surface TEXT,
    ratio_chambres_surface FLOAT,
    titre TEXT,
    lien TEXT
);

-- =========================
-- OBT TABLE (ML SCHEMA)
-- =========================
CREATE TABLE IF NOT EXISTS ml_schema.obt_annonces (
    id SERIAL PRIMARY KEY,
    prix FLOAT,
    prix_par_m2 FLOAT,
    age_bien INT,
    categorie_prix TEXT,
    categorie_surface TEXT,
    ratio_chambres_surface FLOAT,
    titre TEXT,
    lien TEXT,
    surface_m2 FLOAT,
    chambres INT,
    salles_de_bain INT,
    etage INT,
    est_neuf BOOLEAN,
    ville TEXT,
    quartier TEXT
);