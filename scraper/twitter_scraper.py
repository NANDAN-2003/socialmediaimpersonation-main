from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import requests
import os

def download_twitter_profile_pic(profile_url, save_path, username, password):
    """
    Logs into Twitter with given credentials, navigates to a profile URL,
    extracts profile name & profile picture, downloads the image to save_path.
    """
    options = Options()
    options.add_argument("--headless=new")  # Run in headless mode
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Chrome(options=options)

    try:
        # Step 1: Open Twitter login
        driver.get("https://twitter.com/login")
        time.sleep(5)

        # Step 2: Enter username
        username_field = driver.find_element(By.NAME, "text")
        username_field.send_keys(username)
        username_field.send_keys(Keys.RETURN)
        time.sleep(3)

        # Step 3: Enter password
        password_field = driver.find_element(By.NAME, "password")
        password_field.send_keys(password)
        password_field.send_keys(Keys.RETURN)
        time.sleep(5)

        # Step 4: Go to target profile
        driver.get(profile_url)
        time.sleep(5)

        # Step 5: Extract profile name
        try:
            profile_name_element = driver.find_element(By.XPATH, '//div[@data-testid="UserName"]/div/div/span')
            profile_name = profile_name_element.text
        except:
            profile_name = "Unknown"

        # Step 6: Extract profile picture URL
        try:
            profile_img_element = driver.find_element(By.XPATH, '//img[contains(@alt, "Image") and contains(@src, "profile_images")]')
            profile_img_url = profile_img_element.get_attribute("src")
        except:
            raise Exception("Could not find profile image on Twitter profile.")

        # Step 7: Download the profile picture
        img_data = requests.get(profile_img_url).content
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'wb') as f:
            f.write(img_data)

        print(f"Downloaded Twitter profile image for {profile_name} → {save_path}")
        return profile_name, save_path

    finally:
        driver.quit()
