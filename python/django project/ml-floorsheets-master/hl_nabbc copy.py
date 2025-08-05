import ast
import pause
from datetime import datetime, date, time

import sys;
import os;
import numpy as np
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys

from selenium_tasks import (
    take_screenshot,
    navigate_to_buy_sell_page,
    place_order,
)
# from database.query import update_status, update_loggedin



user_details = {"broker_no": 34, "username": "20240153765", "password": "Kkabir2024#"}
refresh_time_list = {"hours": 11,"mins": 0, "secs": 10, "microsecs": 121212}
first_attempt_time_list = {"hours": 11,"mins": 0, "secs": 12, "microsecs": 222222}
close_time_list = {"hours": 15, "mins": 1, "secs": 47, "microsecs": 333333}

# check the image size in bytes and shape of image
def qualify_image_dimensions(image, min_image_width_height=20):
    if isinstance(image, np.ndarray):
        image_width, image_height, image_channel = image.shape
    else:
        raise ValueError('Image must be numpy ndarray .')

    if image_width < min_image_width_height or image_height < min_image_width_height:
        raise ValueError('Image width and/or height must be greater than minimum values provided.')
    else:
        return 1


def get_driver():
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36"
    chrome_options = webdriver.ChromeOptions()
    
    # options.headless = True
    chrome_options.add_argument("--headless");
    # chrome_options.add_argument("--headless=old")
    # options.add_argument(f"user-agent={ua}")
    chrome_options.add_argument("--no-sandbox")
    # chrome_options.add_argument(f"user-data-dir=datadir/{client_code}-{tms}")
    # if not settings.DEBUG or settings.DOCKER:
    #     chrome_options.add_argument("--headless")
        # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-capture")
    chrome_options.add_argument(f"user-agent={user_agent}")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # if not settings.DEBUG:
    #     chrome_options.add_argument("--remote-debugging-port=9222")
    driver = webdriver.Chrome(options=chrome_options)
    url = f"https://tms{user_details['broker_no']}.nepsetms.com.np/login"
    driver.get(url)
    return driver

def login(driver, client_code, password):
    
    LOGGED_IN = False
    COUNTER = 0
    UPDATE_LOGIN = False
    while not LOGGED_IN:
        if COUNTER > 15:
            UPDATE_LOGIN = False
            break
        try:
            captcha = take_screenshot(driver)
            print(captcha)
            username_field = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[1]/input",
            )
            if username_field.get_attribute("value"):
                username_field.clear()
            username_field.send_keys(client_code)
            # logger.info(f"CHUK_TMS: Login attempt for {client_code}")

            password_field = driver.find_element(By.XPATH, '//*[@id="password-field"]')
            password_field.send_keys(password)

            captcha_field = driver.find_element(By.XPATH, '//*[@id="captchaEnter"]')
            captcha_field.send_keys(captcha)
            # captcha_field.send_keys('aaa')

            login_button = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[4]/input",
            )
            # time.sleep(5)
            login_button.click()
            
            pause.seconds(5)
            COUNTER = COUNTER + 1
            UPDATE_LOGIN = True

        except NoSuchElementException:
            LOGGED_IN = True

    return LOGGED_IN, UPDATE_LOGIN


def on_message_callback():
    driver = get_driver()
        
    attempt_login, update_login = login(driver, user_details["username"], user_details["password"])
    if not attempt_login:
        print('sss')
    else: 
        print('success')
    
    navigate_to_buy_sell_page(driver)

    this_day = date.today()
    t = time(refresh_time_list["hours"], refresh_time_list["mins"], refresh_time_list["secs"], refresh_time_list["microsecs"])
    refresh_time = datetime.combine(this_day, t)
    print(refresh_time)

    pause.until(refresh_time)
    driver.refresh()

    print('-----------------------------')

    
    t = time(first_attempt_time_list["hours"], first_attempt_time_list["mins"], first_attempt_time_list["secs"], first_attempt_time_list["microsecs"])
    first_attempt_time = datetime.combine(this_day, t)
    print(first_attempt_time)
    pause.until(first_attempt_time)

    pause.milliseconds(1)
    this_time = datetime.today().time()
    print(this_time)

    t = time(close_time_list["hours"], close_time_list["mins"], close_time_list["secs"], close_time_list["microsecs"])
    close_time = datetime.combine(this_day, t)
    print(close_time)


    while(close_time.time() > this_time):
        place_order(
                driver=driver,
                symbol='SINDU',
                quantity=150,
                price=1140,
                buy_or_sell="SELL"
            )
        pause.milliseconds(10)
        this_time = datetime.today().time()
        
 
    pause.seconds(5)

    if driver:
        driver.quit()
        driver.close()


on_message_callback()