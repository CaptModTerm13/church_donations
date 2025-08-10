import os
import threading
import time
from contextlib import contextmanager

import pytest
from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.by import By
from werkzeug.serving import make_server

from app import create_app, db

# NOTE: This test uses Firefox in headless mode. Requires geckodriver in PATH.
# If unavailable, test is skipped.

def geckodriver_available():
    from shutil import which
    return which('geckodriver') is not None

@pytest.mark.skipif(not geckodriver_available(), reason='geckodriver not installed')
class TestSeleniumUI:
    @pytest.fixture(scope='class', autouse=True)
    def server(self):
        app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://', 'WTF_CSRF_ENABLED': False, 'PAGINATION_PAGE_SIZE': 5})
        with app.app_context():
            db.create_all()
        srv = make_server('127.0.0.1', 5005, app)
        thread = threading.Thread(target=srv.serve_forever)
        thread.daemon = True
        thread.start()
        time.sleep(0.5)
        yield
        srv.shutdown()
        thread.join(timeout=2)

    def test_form_submission_and_reports(self):
        opts = FirefoxOptions()
        opts.add_argument('-headless')
        driver = webdriver.Firefox(options=opts)
        try:
            driver.get('http://127.0.0.1:5005/')
            # Fill form
            driver.find_element(By.NAME, 'date_of_payment').send_keys('2024-01-01')
            driver.find_element(By.NAME, 'payee_name').send_keys('Selenium User')
            driver.find_element(By.NAME, 'offered_amount').clear(); driver.find_element(By.NAME, 'offered_amount').send_keys('100')
            driver.find_element(By.ID, 'installment1').send_keys('40')
            driver.find_element(By.ID, 'installment2').send_keys('30')
            driver.find_element(By.ID, 'installment4').send_keys('20')
            driver.find_element(By.CSS_SELECTOR, 'form button[type=submit]').click()
            time.sleep(0.3)
            # Navigate to reports
            driver.get('http://127.0.0.1:5005/reports?name=Selenium+User&date=2024-01-01')
            time.sleep(0.2)
            body = driver.page_source
            assert 'Selenium User' in body
        finally:
            driver.quit()
