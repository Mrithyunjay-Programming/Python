from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()

driver.get("https://www.wikipedia.org")

search_box = driver.find_element(by=By.NAME, value="search")
# submit_btn = driver.find_element(by=by)

search_box.send_keys("Selenium")

print(search_box.get_attribute("id"))

# driver.quit()
