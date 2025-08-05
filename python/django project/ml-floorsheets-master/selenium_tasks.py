import base64
import time
from config import settings

from config.logger import LoggerBase
import main
from io import BytesIO
from PIL import Image
import numpy as np
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys

def take_screenshot(driver):
    
    class_element = driver.find_element(
        By.XPATH,
        "/html/body/app-root/app-login/div/div/div[2]/form/div[3]/div[2]/div/img",
    )

    screenshot = class_element.screenshot_as_png

    image = Image.open(BytesIO(screenshot))
    image_array = np.array(image)
    response = main.get_ocr_character_recognition(image_array)
    result = ""
    for element in response[0]:
        result += str(element)
    return result


def navigate_to_buy_sell_page(driver):
    time.sleep(0.5)
    order_management_button = driver.find_element(
        By.XPATH, "/html/body/app-root/tms/app-menubar/aside/nav/ul/li[10]/a/span/span"
    )
    order_management_button.click()
    time.sleep(0.5)
    buy_sell_button = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/app-menubar/aside/nav/ul/li[10]/ul/li[1]/a/span",
    )
    buy_sell_button.click()
 

def place_order(driver, symbol, quantity, price, buy_or_sell):
    # print('order called')
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
    # symbol_select = driver.find_element(By.XPATH, '/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/typeahead-container/button[1]')
    # symbol_select.click()
    time.sleep(0.6)
    symbol_field.send_keys(Keys.TAB)
    symbol_field.send_keys(Keys.RETURN)
    

    price_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[4]/input",
    )
    price_field.clear()
    max_price_range = float(price_field.get_attribute('max'))
    base_price = round(max_price_range / 1.02, 1)
    
    lowest_price = round(base_price / 1.02, 1)
    print('-------------------------')
    print(str(symbol) + '-- My price: ' + str(price) + ' [Max price: ' + str(max_price_range) + ' - Low price: ' + str(lowest_price) + ' ]')
    print('-------------------------')

    toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

    # print(len(toasty_field))
    if(len(toasty_field) > 0):
            driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

    
    if(price >= lowest_price and price <= max_price_range):
        price_field.send_keys(price)
    
        quantity_field = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[3]/input",
        )
        quantity_field.clear()
        quantity_field.send_keys(quantity)
        
        toasty_field = driver.find_elements(
                By.ID,
                "toasty",
            )

        print(len(toasty_field))
        if(len(toasty_field) > 0):
                driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

        
        if buy_or_sell == "BUY":
            buy_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[3]",
            )
            buy_toggle.click()
        
        elif buy_or_sell == "SELL":
            sell_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[1]",
            )
            sell_toggle.click()
        
        execute_button = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[3]/div[2]/button[1]",
        )
        if settings.DEBUG:
            print("DEBUG mode. Execute button found, simulating click")
        else:
            print("PROD mode. Execute button found, clicking execute button")
            execute_button.click()
        
        return 'success'
    
    else:
        symbol_field.clear()
        return 'fail'
    

def place_order_with_enter(driver, symbol, quantity, price, buy_or_sell):
    print('order called')
    
    toasty_field = driver.find_elements(
                By.ID,
                "toasty",
            )

    print(len(toasty_field))
    if(len(toasty_field) > 0):
            driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

    if buy_or_sell == "BUY":
        buy_toggle = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[3]",
        )
        buy_toggle.click()
    
    elif buy_or_sell == "SELL":
        sell_toggle = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[1]",
        )
        sell_toggle.click()
    
    
    
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
  
    time.sleep(0.6)
    symbol_field.send_keys(Keys.TAB)
    symbol_field.send_keys(Keys.RETURN)
  
    price_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[4]/input",
    )
    price_field.clear()
    max_price_range = float(price_field.get_attribute('max'))
    base_price = round(max_price_range / 1.02, 1)
    print('-------------------------')
    print(max_price_range)
    print(base_price)
    print('-------------------------')

    toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

    print(len(toasty_field))
    if(len(toasty_field) > 0):
            driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

    
    if(price >= base_price and price <= max_price_range):
        price_field.send_keys(price)
    
        quantity_field = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[3]/input",
        )
        quantity_field.clear()
        quantity_field.send_keys(quantity)
        
        
        execute_button = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[3]/div[2]/button[1]",
        )
        if settings.DEBUG:
            print("DEBUG mode. Execute button found, simulating click")
        else:
            print("PROD mode. Execute button found, clicking execute button")
            execute_button.click()
        
        return 'success'
    
    else:
        symbol_field.clear()
        return 'fail'



def place_mkt_order(driver, symbol, quantity, buy_or_sell):
    print('order called')

    order_type_list = driver.find_elements(
            By.XPATH,
            "//div[@class='order__form--ordertype']/div")
        

    print(len(order_type_list))
    label_markup = order_type_list[1].find_element(By.CSS_SELECTOR, '.np__check')
    label_markup.click()
    # input_selector_text = label_markup.find_element(By.TAG_NAME, 'span').text
    # print(input_selector_text)
    
    
    symbol_field = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[2]/input",
    )
    symbol_field.clear()
    symbol_field.send_keys(symbol)
    time.sleep(0.5)

    symbol_field.send_keys(Keys.TAB)
    
    try:
        quantity_field = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[2]/div[3]/input",
        )
        print('...............')
       
        print('...............')
        quantity_field.clear()
        quantity_field.send_keys(quantity)
    except NoSuchElementException: 
        print("element not found") 


    
    if buy_or_sell == "BUY":
        toasty_field = driver.find_elements(
            By.ID,
            "toasty",
        )

        print(len(toasty_field))
        if(len(toasty_field) > 0):
                driver.execute_script("arguments[0].style.display = 'none';", toasty_field[0])

        
        try:
            buy_toggle = driver.find_element(
                By.XPATH,
                "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[3]",
            )
            print('......buy found.........')
       
            print('...............')
            buy_toggle.click()
        except NoSuchElementException: 
            print("buy not found") 

    
    elif buy_or_sell == "SELL":
        sell_toggle = driver.find_element(
            By.XPATH,
            "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[1]/div[2]/app-three-state-toggle/div/div/label[1]",
        )
        sell_toggle.click()
    
    execute_button = driver.find_element(
        By.XPATH,
        "/html/body/app-root/tms/main/div/div/app-member-client-order-entry/div/div/div[3]/form/div[3]/div[2]/button[1]",
    )
    if settings.DEBUG:
        print("DEBUG mode. Execute button found, simulating click")
    else:
        print("PROD mode. Execute button found, clicking execute button")
        execute_button.click()
    



def initiate_user(
    client_code, password, tms, symbol, quantity, price, buy_or_sell, email=None
):
    logger = LoggerBase().get_logger()
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36"
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument(f"user-data-dir=datadir/{client_code}-{tms}")
    if not settings.DEBUG:
        chrome_options.add_argument("--headless")
    if settings.DOCKER:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-capture")
    chrome_options.add_argument(f"user-agent={user_agent}")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-debugging-port=9222")
    driver = webdriver.Chrome(options=chrome_options)
    url = f"https://{tms}.nepsetms.com.np/login"
    driver.get(url)

    LOGGED_IN = False

    while not LOGGED_IN:
        try:
            class_element = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[3]/div[2]/div/img",
            )

            screenshot = class_element.screenshot_as_png

            image = Image.open(BytesIO(screenshot))
            image_array = np.array(image)
            response = main.get_ocr_character_recognition(image_array)
            result = ""
            for element in response[0]:
                result += str(element)
            captcha = result

            username_field = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[1]/input",
            )
            if username_field.get_attribute("value"):
                username_field.clear()
            username_field.send_keys(client_code)

            password_field = driver.find_element(By.XPATH, '//*[@id="password-field"]')
            password_field.send_keys(password)

            captcha_field = driver.find_element(By.XPATH, '//*[@id="captchaEnter"]')
            captcha_field.send_keys(captcha)

            login_button = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[4]/input",
            )
            login_button.click()
            time.sleep(5)

        except NoSuchElementException:
            LOGGED_IN = True

    place_order(driver, symbol, quantity, price, buy_or_sell, logger)

    time.sleep(1)
    driver.close()
    return "done"


def get_driver(client_code, tms):
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36"
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--no-sandbox")
    # chrome_options.add_argument(f"user-data-dir=datadir/{client_code}-{tms}")
    if not settings.DEBUG or settings.DOCKER:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-capture")
    chrome_options.add_argument(f"user-agent={user_agent}")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # if not settings.DEBUG:
    #     chrome_options.add_argument("--remote-debugging-port=9222")
    driver = webdriver.Chrome(options=chrome_options)
    url = f"https://tms34.nepsetms.com.np/login"
    driver.get(url)
    return driver


def login(driver, client_code, password, logger):
    LOGGED_IN = False
    COUNTER = 0
    UPDATE_LOGIN = False
    while not LOGGED_IN:
        if COUNTER > 5:
            UPDATE_LOGIN = False
            break
        try:
            captcha = take_screenshot(driver, logger)
            username_field = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[1]/input",
            )
            if username_field.get_attribute("value"):
                username_field.clear()
            username_field.send_keys(client_code)
            logger.info(f"CHUK_TMS: Login attempt for {client_code}")

            password_field = driver.find_element(By.XPATH, '//*[@id="password-field"]')
            password_field.send_keys(password)

            captcha_field = driver.find_element(By.XPATH, '//*[@id="captchaEnter"]')
            captcha_field.send_keys(captcha)

            login_button = driver.find_element(
                By.XPATH,
                "/html/body/app-root/app-login/div/div/div[2]/form/div[4]/input",
            )
            login_button.click()
            time.sleep(3)
            COUNTER = COUNTER + 1
            UPDATE_LOGIN = True

        except NoSuchElementException:
            LOGGED_IN = True

    return LOGGED_IN, UPDATE_LOGIN
