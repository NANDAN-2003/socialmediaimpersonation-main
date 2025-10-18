from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import requests

def download_instagram_profile_pic(profile_url, save_path, username, password):
    options = Options()
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)

    try:
        # Login
        driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(3)

        driver.find_element("name", "username").send_keys(username)
        driver.find_element("name", "password").send_keys(password)
        driver.find_element("xpath", "//button[@type='submit']").click()
        time.sleep(5)

        # Go to profile
        driver.get(profile_url)
        time.sleep(5)

        # Extract profile picture
        img_element = driver.find_element("xpath", "//img[contains(@alt, 'profile picture')]")
        img_url = img_element.get_attribute("src")

        # Download image
        img_data = requests.get(img_url).content
        with open(save_path, "wb") as f:
            f.write(img_data)

    finally:
        driver.quit()
