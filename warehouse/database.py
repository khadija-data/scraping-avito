import os
import urllib.parse
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# =========================
# LOAD ENV
# =========================
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = urllib.parse.quote_plus(os.getenv("DB_PASSWORD"))
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# =========================
# CREATE DB URL
# =========================
url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(url, echo=False)

# =========================
# TEST CONNECTION
# =========================
try:
    with engine.connect() as conn:
        print("✅ CONNECTION OK")
except Exception as e:
    raise Exception(f"❌ DB CONNECTION FAILED: {e}")

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("staging/annonces_features.csv", encoding="utf-8")

# =========================
# SAFE COLUMN CREATION
# =========================
if "ville" not in df.columns or "quartier" not in df.columns:
    if "ville_quartier" in df.columns:
        split = df["ville_quartier"].astype(str).str.split("_", n=1, expand=True)
        df["ville"] = split[0]
        df["quartier"] = split[1].fillna("Non précisé")
    else:
        raise ValueError("❌ Missing 'ville_quartier' column")

# =========================
# DIM LOCALISATION
# =========================
dim_loc = df[["ville", "quartier"]].drop_duplicates()

dim_loc.to_sql(
    "dim_localisation",
    engine,
    schema="bi_schema",
    if_exists="replace",   # safer for ETL pipelines
    index=False
)

# =========================
# DIM CARACTERISTIQUES
# =========================
dim_feat = df[[
    "surface_m2",
    "chambres",
    "salles_de_bain",
    "etage",
    "est_neuf"
]].drop_duplicates()

dim_feat.to_sql(
    "dim_caracteristiques",
    engine,
    schema="bi_schema",
    if_exists="replace",
    index=False
)

# =========================
# FACT TABLE
# =========================
fact = df[
    [
        "prix",
        "prix_par_m2",
        "age_bien",
        "categorie_prix",
        "categorie_surface",
        "ratio_chambres_surface",
        "titre",
        "lien",
    ]
]

fact.to_sql(
    "fact_annonce",
    engine,
    schema="bi_schema",
    if_exists="replace",
    index=False
)

# =========================
# ML SCHEMA (OBT)
# =========================
df.to_sql(
    "obt_annonces",
    engine,
    schema="ml_schema",
    if_exists="replace",
    index=False
)

# =========================
# DONE
# =========================
print("✅ Data successfully loaded into Data Warehouse")
print(f"Rows inserted: {len(df)}")