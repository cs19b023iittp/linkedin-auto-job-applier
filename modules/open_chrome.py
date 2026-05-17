import os

from modules.helpers import get_default_temp_profile, make_directories
from config.settings import run_in_background, stealth_mode, disable_extensions, safe_mode, file_name, failed_file_name, logs_folder_path, generated_resume_path
from config.questions import default_resume_path
if stealth_mode:
    import undetected_chromedriver as uc
else: 
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    # from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from modules.helpers import find_default_profile_directory, critical_error_log, print_lg, configure_driver_timeouts
from selenium.common.exceptions import SessionNotCreatedException


def _prepare_uc_chromedriver_cache() -> None:
    '''Avoid WinError 183 when undetected-chromedriver target file already exists.'''
    appdata = os.environ.get("APPDATA", "")
    if not appdata:
        return
    target = os.path.join(appdata, "undetected_chromedriver", "undetected_chromedriver.exe")
    if os.path.isfile(target):
        try:
            os.remove(target)
        except OSError:
            pass


def createChromeSession(isRetry: bool = False):
    make_directories([file_name,failed_file_name,logs_folder_path+"/screenshots",default_resume_path,generated_resume_path+"/temp"])
    # Set up WebDriver with Chrome Profile
    options = uc.ChromeOptions() if stealth_mode else Options()
    if run_in_background:   options.add_argument("--headless")
    if disable_extensions:  options.add_argument("--disable-extensions")

    print_lg("IF YOU HAVE MORE THAN 10 TABS OPENED, PLEASE CLOSE OR BOOKMARK THEM! Or it's highly likely that application will just open browser and not do anything!")
    profile_dir = find_default_profile_directory()
    if isRetry:
        print_lg("Will login with a guest profile, browsing history will not be saved in the browser!")
    elif profile_dir and not safe_mode:
        options.add_argument(f"--user-data-dir={profile_dir}")
    else:
        print_lg("Logging in with a guest profile, Web history will not be saved!")
        guest = get_default_temp_profile()
        os.makedirs(guest, exist_ok=True)
        options.add_argument(f"--user-data-dir={guest}")
    if stealth_mode:
        print_lg("Downloading Chrome Driver... This may take some time. Undetected mode requires download every run!")
        _prepare_uc_chromedriver_cache()
        try:
            driver = uc.Chrome(options=options)
        except OSError:
            _prepare_uc_chromedriver_cache()
            driver = uc.Chrome(options=options)
    else:
        driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    configure_driver_timeouts(driver)
    wait = WebDriverWait(driver, 15)
    actions = ActionChains(driver)
    return options, driver, actions, wait

try:
    options, driver, actions, wait = None, None, None, None
    options, driver, actions, wait = createChromeSession()
except SessionNotCreatedException as e:
    critical_error_log("Failed to create Chrome Session, retrying with guest profile", e)
    options, driver, actions, wait = createChromeSession(True)
except Exception as e:
    from config.settings import author_repo
    msg = f'Seems like Google Chrome is out dated. Update browser and try again!\n\nIf issue persists, set safe_mode = True in config/settings.py\n\nProject: {author_repo}'
    if isinstance(e,TimeoutError): msg = "Couldn't download Chrome-driver. Set stealth_mode = False in config!"
    print_lg(msg)
    critical_error_log("In Opening Chrome", e)
    from pyautogui import alert
    alert(msg, "Error in opening chrome")
    if driver is not None:
        try:
            driver.quit()
        except Exception:
            pass
    raise SystemExit(1)
    
