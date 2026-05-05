import pandas as pd
from datetime import datetime

df = pd.read_csv("annonces_clean.csv")

# ══════════════════════════════════════
# 1. PRIX PAR M²
# ══════════════════════════════════════
df["prix_par_m2"] = (df["prix"] / df["surface_m2"]).round(2)


# ══════════════════════════════════════
# 2. ÂGE DU BIEN
# ══════════════════════════════════════
annee_actuelle = datetime.now().year
df["age_bien"] = annee_actuelle - df["annee_construction"]


# ══════════════════════════════════════
# 3. INDICATEURS GÉOGRAPHIQUES
# ══════════════════════════════════════
# Séparer ville et quartier
df[["ville", "quartier"]] = df["ville_quartier"].str.split("_", n=1, expand=True)

# Nettoyer
df["ville"]     = df["ville"].str.replace("_", " ").str.title().str.strip()
df["quartier"]  = df["quartier"].str.replace("_", " ").str.title().str.strip()
df["quartier"] = df["quartier"].fillna("Non précisé")
df["ville"] = df["ville"].fillna(df["ville_quartier"].str.replace("_", " ").str.title())


# ══════════════════════════════════════
# 4. VARIABLES ENRICHIES MÉTIER
# ══════════════════════════════════════

# Catégorie de prix
def categorie_prix(prix):
    if prix < 300_000:
        return "Bas"
    elif prix < 700_000:
        return "Moyen"
    elif prix < 1_500_000:
        return "Élevé"
    else:
        return "Luxe"

df["categorie_prix"] = df["prix"].apply(categorie_prix)

# Catégorie de surface
def categorie_surface(s):
    if s < 50:
        return "Studio"
    elif s < 100:
        return "Petit"
    elif s < 200:
        return "Moyen"
    else:
        return "Grand"

df["categorie_surface"] = df["surface_m2"].apply(categorie_surface)

# Bien neuf ou ancien
df["est_neuf"] = (df["age_bien"] <= 5).astype(int)

# Ratio chambres / surface
df["ratio_chambres_surface"] = (df["chambres"] / df["surface_m2"]).round(4)


# ══════════════════════════════════════
# 5. VÉRIFICATION
# ══════════════════════════════════════
print(df[["prix", "surface_m2", "prix_par_m2", "age_bien",
          "ville", "quartier", "categorie_prix",
          "categorie_surface", "est_neuf"]].head(5))

print(f"\nNombre de colonnes : {df.shape[1]}")
print(f"Nombre de lignes   : {df.shape[0]}")

# Sauvegarder
df.to_csv("annonces_features.csv", index=False)
print("\nFichier sauvegardé : annonces_features.csv")