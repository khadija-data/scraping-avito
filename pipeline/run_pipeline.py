import subprocess
import logging
import time

# ==========================================
# LOGGING CONFIG
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="pipeline.log",
    filemode="a"
)

console = logging.StreamHandler()
console.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

console.setFormatter(formatter)

logging.getLogger().addHandler(console)

# ==========================================
# PIPELINE STEPS
# ==========================================

steps = [
    ("SCRAPING",             "python extract/scraper.py"),
    ("CLEAN",                "python clean/cleaner.py"),
    ("FEATURE_ENGINEERING",  "python clean/Feature_Engineering.py"),
    ("WAREHOUSE",            "python warehouse/creation.py"),
]

# ==========================================
# EXECUTION FUNCTION
# ==========================================

def run_step(name, command, retries=3):

    attempt = 1

    while attempt <= retries:

        logging.info(f"START {name} | Attempt {attempt}")

        try:

            result = subprocess.run(
                command,
                shell=True,
                check=True
            )

            logging.info(f"{name} SUCCESS")

            return True

        except subprocess.CalledProcessError as e:

            logging.error(f"{name} FAILED")

            attempt += 1

            time.sleep(5)

    logging.critical(f"{name} FAILED AFTER {retries} RETRIES")

    return False

# ==========================================
# MAIN PIPELINE
# ==========================================

def run_pipeline():

    logging.info("===================================")
    logging.info("PIPELINE STARTED")
    logging.info("===================================")

    for name, command in steps:

        success = run_step(name, command)

        if not success:

            logging.critical("PIPELINE STOPPED")

            return

    logging.info("===================================")
    logging.info("PIPELINE FINISHED SUCCESSFULLY")
    logging.info("===================================")

# ==========================================
# AUTO EXECUTION
# ==========================================

if __name__ == "__main__":

    while True:

        run_pipeline()

        logging.info("WAITING 1 HOUR BEFORE NEXT RUN")

        time.sleep(3600)