import time
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.webdriver import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from plyer import notification


def fetch_terror():
    options = Options()
    # options.add_argument("--headless=new")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://www.d2tz.info/online")

    wait = WebDriverWait(driver, 15)
    time.sleep(5)

    try:
        current_terror = wait.until(EC.presence_of_element_located(
            (By.XPATH, "/html/body/div[1]/div[3]/div[2]/div/table/tbody/tr[2]/td[2]/div/div")
        )).text.rsplit(" ", 1)[0]

        next_terror = wait.until(EC.presence_of_element_located(
            (By.XPATH, "/html/body/div[1]/div[3]/div[2]/div/table/tbody/tr[1]/td[2]/div/div")
        )).text.rsplit(" ", 2)[0]

        print(f"✅ {datetime.now()}: current_terror: {current_terror}, next_terror: {next_terror}")

        notification.notify(
            title="Next terror zone",
            message=next_terror,
            timeout=5
        )
    except Exception as e:
        print(f"❌ {datetime.now()}: Could not find elements: {e}")
    finally:
        driver.quit()

def wait_until_next_hour_plus_5():
    now = datetime.now()
    # Calculate next run time (next hour at minute 5)
    next_run = (now.replace(minute=5, second=0, microsecond=0) + timedelta(hours=1)) \
               if now.minute >= 5 else now.replace(minute=5, second=0, microsecond=0)
    delta = (next_run - now).total_seconds()
    print(f"⏳ Waiting {int(delta)} seconds until next run at {next_run.strftime('%H:%M:%S')}")
    time.sleep(delta)

if __name__ == "__main__":
    while True:
        wait_until_next_hour_plus_5()
        fetch_terror()