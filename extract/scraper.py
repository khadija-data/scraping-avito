import pandas as pd
import time
import random
import re
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

# ----------------------------
# 1. CONFIGURATION
# ----------------------------
options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)
options.add_argument("--window-size=1920,1080")
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(options=options)
driver.execute_cdp_cmd(
    "Page.addScriptToEvaluateOnNewDocument",
    {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
)

# ----------------------------
# 2. PARAMÈTRES PAGINATION
# ----------------------------
BASE_URL   = "https://www.avito.ma/fr/maroc/immobilier"
MAX_PAGES  = 6        # ← 6 pages × ~38 annonces = ~200+ liens
CSV_PATH   = "data/annonces_immobilier.csv"
os.makedirs("data", exist_ok=True)

# Créer CSV avec en-tête
COLONNES = ["titre", "prix", "ville_quartier", "surface_m2",
            "chambres", "salles_de_bain", "etage", "annee_construction", "lien"]
pd.DataFrame(columns=COLONNES).to_csv(CSV_PATH, index=False, encoding="utf-8-sig")

# ----------------------------
# 3. COLLECTER TOUTES LES URLs (multi-pages)
# ----------------------------
all_urls = set()

for page_num in range(1, MAX_PAGES + 1):
    # Avito : ?o=1, ?o=2, ?o=3 ...
    url = BASE_URL if page_num == 1 else f"{BASE_URL}?o={page_num}"
    print(f"\n📄 Page {page_num}/{MAX_PAGES} → {url}")

    try:
        driver.get(url)
        time.sleep(random.uniform(3, 5))

        # Scroll pour charger le lazy-load
        for _ in range(5):
            driver.execute_script("window.scrollBy(0, 700);")
            time.sleep(random.uniform(1, 1.8))
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)

        # Collecter les liens de la page
        elements = driver.find_elements(By.CSS_SELECTOR, "[class*='listing'] a")
        page_urls = {
            a.get_attribute("href")
            for a in elements
            if a.get_attribute("href")
            and "avito.ma" in a.get_attribute("href")
            and a.get_attribute("href").endswith(".htm")
        }

        new_urls = page_urls - all_urls
        all_urls.update(page_urls)
        print(f"   ✅ {len(new_urls)} nouvelles URLs | Total : {len(all_urls)}")

        # Arrêt si la page ne ramène rien de nouveau (fin du catalogue)
        if len(new_urls) == 0:
            print("   ⚠️  Aucune nouvelle URL → fin de pagination")
            break

    except KeyboardInterrupt:
        print("\n⏹️  Collecte interrompue")
        break
    except Exception as e:
        print(f"   ❌ Erreur page {page_num} : {e}")
        continue

    time.sleep(random.uniform(2, 4))

urls = list(all_urls)
print(f"\n🔗 Total URLs collectées : {len(urls)}")

# ----------------------------
# 4. VISITER CHAQUE ANNONCE
# ----------------------------
def extraire_prix(driver, page_text):
    selectors = [
        "[class*='price']:not([class*='old'])",
        "[data-testid*='price']",
        "span[class*='sc-'][class*='price']",
    ]
    for sel in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            txt = el.text.strip()
            if txt and "connecter" not in txt.lower() and len(txt) < 30:
                return txt
        except:
            continue
    match = re.search(r"([\d\s]{3,12}(?:DH|MAD|dh|mad))", page_text)
    return match.group(1).strip() if match else "Non affiché"

def extraire_etage(page_text):
    patterns = [
        r"(\d+)\s*[eè][mè]?\s*[eé]tage",
        r"[eé]tage\s*[:\-]?\s*(\d+)",
        r"niveau\s*[:\-]?\s*(\d+)",
        r"(\d+)\s*niveau",
        r"(\d+)\s*[eé]tage",
    ]
    for p in patterns:
        m = re.search(p, page_text, re.IGNORECASE)
        if m:
            return m.group(1)
    if re.search(r"\brez.de.chauss[eé]e\b|\bRDC\b", page_text, re.IGNORECASE):
        return "0"
    if re.search(r"\bdernier\s*[eé]tage\b", page_text, re.IGNORECASE):
        return "dernier"
    return None

compteur_ok = 0

for i, lien in enumerate(urls):
    try:
        driver.get(lien)
        time.sleep(random.uniform(2, 3.5))
        page_text = driver.find_element(By.TAG_NAME, "body").text

        # Titre
        try:
            titre = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
        except:
            titre = None

        # Prix
        prix = extraire_prix(driver, page_text)

        # Ville depuis l'URL
        m = re.search(r"avito\.ma/fr/([^/]+)/", lien)
        ville = m.group(1).replace("-", " ").title() if m else None

        # Surface
        m = re.search(r"(\d+)\s*m²", page_text, re.IGNORECASE)
        surface = m.group(1) if m else None

        # Chambres
        m = re.search(r"(\d+)\s*chambre", page_text, re.IGNORECASE)
        chambres = m.group(1) if m else None

        # Salles de bain
        m = re.search(r"(\d+)\s*salle[s]?\s*de\s*bain", page_text, re.IGNORECASE)
        salles_bain = m.group(1) if m else None

        # Étage
        etage = extraire_etage(page_text)

        # Année
        m = re.search(r"(19[5-9]\d|20[0-2]\d)", page_text)
        annee = m.group(1) if m else None

        row = {
            "titre": titre, "prix": prix, "ville_quartier": ville,
            "surface_m2": surface, "chambres": chambres,
            "salles_de_bain": salles_bain, "etage": etage,
            "annee_construction": annee, "lien": lien
        }

        # Sauvegarde immédiate
        pd.DataFrame([row]).to_csv(
            CSV_PATH, mode="a", header=False, index=False, encoding="utf-8-sig"
        )
        compteur_ok += 1
        print(f"[{i+1}/{len(urls)}] ✅ {titre} | {prix} | {ville} | étage: {etage}")

    except KeyboardInterrupt:
        print(f"\n⏹️  Arrêté — {compteur_ok} annonces déjà sauvegardées")
        break
    except Exception as e:
        print(f"[{i+1}/{len(urls)}] ❌ {e}")
        continue

    time.sleep(random.uniform(1.5, 3))

# ----------------------------
# 5. RÉSUMÉ
# ----------------------------
df = pd.read_csv(CSV_PATH)
print(f"\n✅ Scraping terminé : {len(df)} annonces dans {CSV_PATH}")
driver.quit()
