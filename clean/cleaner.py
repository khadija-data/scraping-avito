import pandas as pd 
from urllib.parse import unquote

df=pd.read_csv("annonces_immobilier.csv")
df["prix"] = (
    df["prix"]
    .str.upper()                        # tout en majuscule → '750dh' devient '750DH'
    .str.replace("DH", "", regex=False)
    .str.replace(r"\s+", "", regex=True)
    .str.strip()
)
df["prix"] = pd.to_numeric(df["prix"], errors="coerce")  # 'Nonaffiché' → NaN
df["chambres"] = df["chambres"].astype("Int64")
df["salles_de_bain"] = df["salles_de_bain"].astype("Int64")
df["etage"] = df["etage"].astype("Int64")

df["titre"] = df["titre"].astype("string")
df["ville_quartier"] = df["ville_quartier"].astype("string")
df["lien"] = df["lien"].astype("string")
print(df.dtypes)
print("\n")
print(df.head(3))


# 2. Imputer avec la médiane (colonnes numériques)
df['surface_m2']    = df['surface_m2'].fillna(df['surface_m2'].median())
df['chambres']      = df['chambres'].fillna(df['chambres'].median())
df['salles_de_bain']= df['salles_de_bain'].fillna(df['salles_de_bain'].median())

# 3. Etage → 0 si manquant (souvent = rez-de-chaussée)
df['etage'] = df['etage'].fillna(0)


df.to_csv("annonces_clean.csv", index=False)

# Supprimer les étages impossibles (> 20 = clairement une erreur)
df = df[df["etage"] <= 20]

# Prix — supprimer outliers IQR
Q1, Q3 = df["prix"].quantile([0.25, 0.75])
IQR = Q3 - Q1
df = df[df["prix"] <= Q3 + 1.5 * IQR]

# Surface — supprimer 0 et outliers
Q1, Q3 = df["surface_m2"].quantile([0.25, 0.75])
IQR = Q3 - Q1
df = df[(df["surface_m2"] > 0) & (df["surface_m2"] <= Q3 + 1.5 * IQR)]

print(f"Lignes restantes : {df.shape[0]}")


df["ville_quartier"] = df["ville_quartier"].apply(unquote)


# Sauvegarder
df.to_csv("annonces_clean.csv", index=False)
print("Fichier sauvegardé !")