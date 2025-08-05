from appium.webdriver import webdriver
from appium.webdriver.common.mobileby import MobileBy # type: ignore
import time

desired_caps = {
    "app": "Microsoft.WindowsCalculator_8wekyb3d8bbwe!App",
    "platformName": "Windows"
}

# Start WinAppDriver server on your machine before executing this script.

driver = webdriver.WebDriver(
    command_executor='http://127.0.0.1:4723',
    desired_capabilities=desired_caps
)

time.sleep(3)  # Let the app initialize properly

# Find elements and interact with them using various WebDriver methods
# For example, to click on buttons:
driver.find_element(MobileBy.NAME, "One").click()  # Clicks on the 'One' button
driver.find_element(MobileBy.NAME, "Plus").click()  # Clicks on the 'Plus' button
driver.find_element(MobileBy.NAME, "Two").click()  # Clicks on the 'Two' button
driver.find_element(MobileBy.NAME, "Equals").click()  # Clicks on the 'Equals' button

time.sleep(3)  # Let the result display properly

# Fetch the result
result = driver.find_element(MobileBy.ACCESSIBILITY_ID, "CalculatorResults").text
print("Result:", result)

# Close the application
driver.quit()
