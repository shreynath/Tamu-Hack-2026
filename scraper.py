import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import requests
from bs4 import BeautifulSoup

# ---------------- CONFIG ----------------
CHROME_DRIVER_PATH = "./chromedriver"
TOYOTA_URL = "https://www.toyota.com/search-inventory/?"
CARGURUS_URL = "https://www.cargurus.com/Cars/inventorylisting/viewDetailsFilterViewInventoryListing.action?zip=00000&inventorySearchWidgetModel.makeCodeList=TOYOTA"
OUTPUT_FILE = "data.js"
# ---------------------------------------

# --- 1. Scrape Toyota new inventory ---
options = webdriver.ChromeOptions()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=options)
driver.get(TOYOTA_URL)
time.sleep(5)  # wait for page to load

vehicles = driver.find_elements(By.CSS_SELECTOR, ".vehicle-item")
toyota_new = []

for v in vehicles:
    try:
        model = v.find_element(By.CSS_SELECTOR, ".model-name").text
        price = v.find_element(By.CSS_SELECTOR, ".vehicle-price").text
        mileage = v.find_element(By.CSS_SELECTOR, ".vehicle-mileage").text
        trim = v.find_element(By.CSS_SELECTOR, ".vehicle-trim").text
        toyota_new.append({
            "model": model,
            "trim": trim,
            "price": price,
            "mileage": mileage
        })
    except:
        continue

driver.quit()

# --- 2. Scrape CarGurus used counts ---
headers = {"User-Agent": "Mozilla/5.0"}
res = requests.get(CARGURUS_URL, headers=headers)
soup = BeautifulSoup(res.text, "html.parser")
count_text = soup.select_one(".totalResultsCount")
car_gurus_count = int(count_text.text.strip().replace(",", "")) if count_text else 0

# --- 3. Combine data into JS ---
data_js = f"const data = {{\n  \"toyota_new\": {json.dumps(toyota_new, indent=2)},\n  \"used_counts\": {{\"CarGurus\": {car_gurus_count}}}\n}};"
with open(OUTPUT_FILE, "w") as f:
    f.write(data_js)

print(f"Scraping complete. Data saved to {OUTPUT_FILE}")