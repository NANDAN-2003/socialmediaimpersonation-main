from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

FACEBOOK_USERNAME = "1nandu2345@gmail.com"
FACEBOOK_PASSWORD = "SREEram!1"

def download_facebook_profile_pic(profile_url, save_path,username, password):
    options = Options()
    options.add_argument("--headless=new")

    # Disable headless to see the browser
    # options.add_argument("--headless=new")  # Comment this line

    driver = webdriver.Chrome(options=options)

    try:
        # Open Facebook login page
        driver.get("https://www.facebook.com/login")
        time.sleep(5)  # Wait for the page to load

        # Fill login form
        driver.find_element(By.ID, "email").send_keys(FACEBOOK_USERNAME)
        driver.find_element(By.ID, "pass").send_keys(FACEBOOK_PASSWORD)
        driver.find_element(By.NAME, "login").click()

        time.sleep(8)  # Give time for login process

        # Debug: print the current URL after login
        print("After login, URL is:", driver.current_url)

        # Go to target profile
        driver.get(profile_url)
        time.sleep(5)

        print("Current page title:", driver.title)

        # Try to find profile picture
        try:
            img_element = driver.find_element(
                By.XPATH, "//image[contains(@xlink:href, 'scontent')]"
            )
            img_url = img_element.get_attribute("xlink:href")

            img_url = img_element.get_attribute("src")
            print("Profile image found:", img_url)
        except:
            print("Could not locate profile picture element.")

    finally:
        driver.quit()
