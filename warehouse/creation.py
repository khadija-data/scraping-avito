from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

# =========================
# LOAD ENV
# =========================
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# =========================
# CONNECTION
# =========================
engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
print(DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME)

# =========================
# CREATE TABLES
# =========================
SQL = """
CREATE SCHEMA IF NOT EXISTS bi_schema;
CREATE SCHEMA IF NOT EXISTS ml_schema;

CREATE TABLE IF NOT EXISTS bi_schema.dim_localisation (
    id SERIAL PRIMARY KEY,
    ville TEXT,
    quartier TEXT
);

CREATE TABLE IF NOT EXISTS bi_schema.dim_caracteristiques (
    id SERIAL PRIMARY KEY,
    surface_m2 FLOAT,
    chambres INT,
    salles_de_bain INT,
    etage INT,
    est_neuf BOOLEAN
);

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
"""

# =========================
# EXECUTE
# =========================
try:
    with engine.begin() as conn:
        conn.execute(text(SQL))
    print("✅ Tables créées avec succès")
except Exception as e:
    print("❌ Erreur :", e)