from config.settings import click_gap, smooth_scroll
from modules.helpers import buffer, print_lg, sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import ElementClickInterceptedException, ElementNotInteractableException

# Click Functions
def wait_span_click(driver: WebDriver, text: str, time: float=5.0, click: bool=True, scroll: bool=True, scrollTop: bool=False) -> WebElement | bool:
    '''
    Finds the span element with the given `text`.
    - Returns `WebElement` if found, else `False` if not found.
    - Clicks on it if `click = True`.
    - Will spend a max of `time` seconds in searching for each element.
    - Will scroll to the element if `scroll = True`.
    - Will scroll to the top if `scrollTop = True`.
    '''
    if text:
        try:
            button = WebDriverWait(driver,time).until(EC.presence_of_element_located((By.XPATH, './/span[normalize-space(.)="'+text+'"]')))
            if scroll:  scroll_to_view(driver, button, scrollTop)
            if click:
                button.click()
                buffer(click_gap)
            return button
        except Exception as e:
            print_lg("Click Failed! Didn't find '"+text+"'")
            # print_lg(e)
            return False

def multi_sel(driver: WebDriver, texts: list, time: float=5.0) -> None:
    '''
    - For each text in the `texts`, tries to find and click `span` element with that text.
    - Will spend a max of `time` seconds in searching for each element.
    '''
    for text in texts:
        ##> ------ Dheeraj Deshwal : dheeraj20194@iiitd.ac.in/dheerajdeshwal9811@gmail.com - Bug fix ------
        wait_span_click(driver, text, time, False)
        ##<
        try:
            button = WebDriverWait(driver,time).until(EC.presence_of_element_located((By.XPATH, './/span[normalize-space(.)="'+text+'"]')))
            scroll_to_view(driver, button)
            button.click()
            buffer(click_gap)
        except Exception as e:
            print_lg("Click Failed! Didn't find '"+text+"'")
            # print_lg(e)

def _click_filter_chip(driver: WebDriver, text: str) -> bool:
    '''Click a filter chip in the All filters panel (exact or case-insensitive match).'''
    safe = text.replace('"', '').strip()
    if not safe:
        return False
    lo = safe.lower()
    for root in ('//div[@role="dialog"]', '//aside', './/'):
        exact = f'{root}//span[normalize-space(.)="{safe}"]' if root != './/' else f'.//span[normalize-space(.)="{safe}"]'
        try:
            el = driver.find_element(By.XPATH, exact)
            scroll_to_view(driver, el)
            el.click()
            buffer(click_gap)
            return True
        except Exception:
            pass
    try:
        for el in driver.find_elements(By.XPATH, f'.//span[contains(translate(normalize-space(.), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), "{lo}")]'):
            label = (el.text or '').strip()
            if not label or len(label) > 80 or lo not in label.lower():
                continue
            scroll_to_view(driver, el)
            el.click()
            buffer(click_gap)
            return True
    except Exception:
        pass
    return False


def multi_sel_noWait(driver: WebDriver, texts: list, actions: ActionChains = None) -> None:
    '''
    - For each text in the `texts`, tries to find and click `span` element with that class.
    - If `actions` is provided, bot tries to search and Add the `text` to this filters list section.
    - Won't wait to search for each element, assumes that element is rendered.
    '''
    for text in texts:
        if _click_filter_chip(driver, text):
            continue
        if actions:
            company_search_click(driver, actions, text)
        else:
            print_lg("Click Failed! Didn't find '" + str(text) + "'")

def boolean_button_click(driver: WebDriver, actions: ActionChains, text: str) -> None:
    '''
    Tries to click on the boolean button with the given `text` text.
    '''
    try:
        list_container = driver.find_element(By.XPATH, './/h3[normalize-space()="'+text+'"]/ancestor::fieldset')
        button = list_container.find_element(By.XPATH, './/input[@role="switch"]')
        scroll_to_view(driver, button)
        actions.move_to_element(button).click().perform()
        buffer(click_gap)
    except Exception as e:
        print_lg("Click Failed! Didn't find '"+text+"'")
        # print_lg(e)

# Find functions
def find_by_class(driver: WebDriver, class_name: str, time: float=5.0) -> WebElement | Exception:
    '''
    Waits for a max of `time` seconds for element to be found, and returns `WebElement` if found, else `Exception` if not found.
    '''
    return WebDriverWait(driver, time).until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))

# Scroll functions
def scroll_to_view(driver: WebDriver, element: WebElement, top: bool = False, smooth_scroll: bool = smooth_scroll) -> None:
    '''
    Scrolls the `element` to view.
    - `smooth_scroll` will scroll with smooth behavior.
    - `top` will scroll to the `element` to top of the view.
    '''
    if top:
        return driver.execute_script('arguments[0].scrollIntoView();', element)
    behavior = "smooth" if smooth_scroll else "instant"
    return driver.execute_script('arguments[0].scrollIntoView({block: "center", behavior: "'+behavior+'" });', element)

def dismiss_blocking_overlays(driver: WebDriver) -> None:
    '''Blur search/typeahead so job list clicks are not intercepted.'''
    try:
        driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
    except Exception:
        pass
    try:
        driver.execute_script("if (document.activeElement) document.activeElement.blur();")
    except Exception:
        pass
    buffer(1)

def safe_click(driver: WebDriver, element: WebElement, scroll_top: bool = False) -> bool:
    '''Click element; recover when the jobs search bar blocks the click.'''
    scroll_to_view(driver, element, scroll_top)
    dismiss_blocking_overlays(driver)
    for attempt in range(3):
        try:
            element.click()
            buffer(click_gap)
            return True
        except (ElementClickInterceptedException, ElementNotInteractableException):
            dismiss_blocking_overlays(driver)
            scroll_to_view(driver, element, False)
            if attempt >= 1:
                try:
                    driver.execute_script("arguments[0].click();", element)
                    buffer(click_gap)
                    return True
                except Exception:
                    pass
            buffer(1)
        except Exception:
            break
    return False

# Enter input text functions
def text_input_by_ID(driver: WebDriver, id: str, value: str, time: float=5.0) -> None | Exception:
    '''
    Enters `value` into the input field with the given `id` if found, else throws NotFoundException.
    - `time` is the max time to wait for the element to be found.
    '''
    username_field = WebDriverWait(driver, time).until(EC.presence_of_element_located((By.ID, id)))
    username_field.send_keys(Keys.CONTROL + "a")
    username_field.send_keys(value)

def click_easy_apply(driver: WebDriver) -> bool:
    '''Click Easy Apply on the job detail pane and wait for the application modal.'''
    dismiss_blocking_overlays(driver)
    xpaths = [
        "//motion.div[contains(@class,'job-details')]//button[contains(@aria-label,'Easy Apply')]",
        "//motion.div[contains(@class,'job-details')]//button[.//span[normalize-space()='Easy Apply']]",
        "//motion.div[contains(@class,'job-details')]//button[contains(@class,'jobs-apply-button')]",
        "//div[contains(@class,'jobs-search__job-details')]//button[contains(@aria-label,'Easy Apply')]",
        "//motion.div[contains(@class,'job-details')]//a[contains(@href,'openSDUIApplyFlow')]",
        "//button[contains(@class,'jobs-apply-button') and contains(@aria-label,'Easy Apply')]",
        "//button[contains(@class,'jobs-apply-button')][.//span[normalize-space()='Easy Apply']]",
        "//button[contains(@class,'jobs-apply-button')]",
        "//a[contains(@href,'openSDUIApplyFlow')]",
    ]
    tabs_before = len(driver.window_handles)
    for xpath in xpaths:
        try:
            btn = WebDriverWait(driver, 4).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            scroll_to_view(driver, btn, True)
            if not safe_click(driver, btn, True):
                continue
            buffer(click_gap)
            if len(driver.window_handles) > tabs_before:
                print_lg("Apply opened a new tab (external apply), not Easy Apply.")
                return False
            WebDriverWait(driver, 8).until(
                EC.presence_of_element_located((By.CLASS_NAME, "jobs-easy-apply-modal"))
            )
            print_lg("Easy Apply modal opened.")
            return True
        except Exception:
            continue
    print_lg("Could not find or open Easy Apply for this job.")
    return False

def try_xp(driver: WebDriver, xpath: str, click: bool=True) -> WebElement | bool:
    try:
        if click:
            driver.find_element(By.XPATH, xpath).click()
            return True
        else:
            return driver.find_element(By.XPATH, xpath)
    except: return False

def try_linkText(driver: WebDriver, linkText: str) -> WebElement | bool:
    try:    return driver.find_element(By.LINK_TEXT, linkText)
    except:  return False

def try_find_by_classes(driver: WebDriver, classes: list[str]) -> WebElement | ValueError:
    for cla in classes:
        try:    return driver.find_element(By.CLASS_NAME, cla)
        except: pass
    raise ValueError("Failed to find an element with given classes")

def company_search_click(driver: WebDriver, actions: ActionChains, companyName: str) -> None:
    '''
    Tries to search and Add the company to company filters list.
    '''
    wait_span_click(driver,"Add a company",1)
    search = driver.find_element(By.XPATH,"(.//input[@placeholder='Add a company'])[1]")
    search.send_keys(Keys.CONTROL + "a")
    search.send_keys(companyName)
    buffer(3)
    actions.send_keys(Keys.DOWN).perform()
    actions.send_keys(Keys.ENTER).perform()
    print_lg(f'Tried searching and adding "{companyName}"')

def text_input(actions: ActionChains, textInputEle: WebElement | bool, value: str, textFieldName: str = "Text") -> None | Exception:
    if textInputEle:
        sleep(1)
        # actions.key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).perform()
        textInputEle.clear()
        textInputEle.send_keys(value.strip())
        sleep(2)
        actions.send_keys(Keys.ENTER).perform()
    else:
        print_lg(f'{textFieldName} input was not given!')