from selenium import webdriver
from selenium.webdriver.edge.service import Service
import time

driver_loc = "/msedgedriver.exe"

options = webdriver.EdgeOptions()
options.add_experimental_option("detach", True)

driver = webdriver.Edge(options=options)

driver.get("https://www.google.com")
