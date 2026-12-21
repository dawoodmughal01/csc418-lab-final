import os
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.getenv("APP_URL", "http://127.0.0.1:8081")
SELENIUM_URL = os.getenv(
    "SELENIUM_URL",
    "http://127.0.0.1:4444/wd/hub"
)

def test_add_task_workflow():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Remote(
        command_executor=SELENIUM_URL,
        options=options
    )

    try:
        driver.get(APP_URL)

        assert "Cloud Task Tracker" in driver.title

        task_name = "Selenium Functional Test SP23-BSE-032"

        driver.find_element(By.ID, "task-title").send_keys(task_name)
        driver.find_element(By.ID, "add-button").click()

        WebDriverWait(driver, 15).until(
            lambda browser: task_name in browser.page_source
        )

        assert task_name in driver.find_element(
            By.ID, "task-list"
        ).text

    except Exception:
        Path("selenium-screenshots").mkdir(exist_ok=True)
        driver.save_screenshot(
            "selenium-screenshots/failed-test.png"
        )
        raise

    finally:
        driver.quit()
