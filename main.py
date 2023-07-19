from selenium import webdriver
from selenium.webdriver.common.by import By

driver = webdriver.Chrome()
driver.get("https://clickspeedtest.com/")

button = driver.find_element(by=By.XPATH, value='//*[@id="clicker"]')
for x in range(20000):
    button.click()
    

# driver.close()