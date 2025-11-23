import json
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configuration
EMAILS_FILE = "EMAILS.txt"         # Path to the text file with one email per line
OUTPUT_FILE = "users.json"          # Path to output JSON file
PASSWORD = "reeza000"  # Common password for all accounts
TOKEN_WAIT_TIMEOUT = 30              # Seconds to wait for token cookie
POLL_INTERVAL = 1                    # Seconds between cookie checks

FirstTime = True
newData = []

os.environ['WDM_LOCAL'] = '1'
os.environ['WDM_CACHE_DIR'] = 'C:\\Temp\\wdm_cache'  # Change this to any writable path


# Initialize Selenium WebDriver
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 20)

# Ensure output file exists with initial structure
if not os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump({"data": []}, f, indent=4)


def login_and_get_token(email, password):
    """
    Logs in with the provided credentials, waits for the 'token' cookie, and returns its value.
    """
    driver.get("https://webook.com/en/login")
    global FirstTime
    if FirstTime:
    # Accept cookies if the prompt appears
        try:
            accept_btn = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, '//*[@id="cookie_consent"]/div/div/button[1]/p')
                )
            )
            accept_btn.click()
            FirstTime = False
        except Exception:
            pass

    # Enter email and password
    email_input = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[data-testid='auth_login_email_input']")
        )
    )
    email_input.clear()
    email_input.send_keys(email)

    password_input = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "input[data-testid='auth_login_password_input']")
        )
    )
    password_input.clear()
    password_input.send_keys(password)

    # Click login button
    login_btn = wait.until(
        EC.element_to_be_clickable((By.ID, "email-login-button"))
    )
    login_btn.click()

    # Poll for token cookie
    end_time = time.time() + TOKEN_WAIT_TIMEOUT
    while time.time() < end_time:
        cookie = driver.get_cookie("token")
        if cookie and cookie.get("value"):
            return cookie["value"]
        time.sleep(POLL_INTERVAL)

    return None


def update_json_file(email, token):
    """
    Reads the existing JSON file, appends a new record, and writes back.
    """
    global newData
    
    data = {"data": []}

    newData.append({email: token})
    data.get("data", []).extend(newData)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)


def main():
    # Read emails from file
    with open(EMAILS_FILE, 'r', encoding='utf-8') as f:
        emails = [line.strip() for line in f if line.strip()]

    for email in emails:
        token = login_and_get_token(email.replace('\u200F', ''), PASSWORD)
        if token:
            print(f"[SUCCESS] Token for {email} retrieved.")
            update_json_file(email, token)
        else:
            print(f"[FAILURE] Token for {email} not found.")
        # Clear cookies for next iteration
        driver.delete_all_cookies()

    driver.quit()


if __name__ == "__main__":
    main()
