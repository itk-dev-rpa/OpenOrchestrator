"""This module contains functions to help with ui tests."""

import socket
import subprocess
import os
import sys
import time
from typing import Callable
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.remote.webelement import WebElement

from OpenOrchestrator.orchestrator.application import get_free_port


ENCRYPTION_KEY = None
SERVER_START_TIMEOUT = 20


def open_orchestrator() -> tuple[webdriver.Chrome, subprocess.Popen]:
    """Open Orchestrator in a Selenium Chrome browser.

    Raises:
        RuntimeError: If the Orchestrator app didn't start.

    Returns:
        A tuple of the Chrome browser logged in to Orchestrator and the
        Popen handle for the Orchestrator subprocess. The caller is
        responsible for terminating the subprocess.
    """
    conn_string = os.environ['CONN_STRING']
    os.environ['ORCHESTRATOR_TEST'] = "True"

    port = get_free_port()
    proc = subprocess.Popen([sys.executable, "-m", "OpenOrchestrator", "o", "--port", str(port), "--dont_show"])  # pylint: disable=consider-using-with

    try:
        _wait_for_server(port, proc)
    except RuntimeError:
        proc.terminate()
        raise

    chrome_options = webdriver.ChromeOptions()
    custom_browser_options = [
        '--disable-search-engine-choice-screen',
        '--disable-dev-shm-usage',
        '--log-level=3',
        '--disable-logging'
        ]
    for option in custom_browser_options:
        chrome_options.add_argument(option)

    browser = webdriver.Chrome(options=chrome_options)  # pylint: disable=not-callable
    browser.implicitly_wait(2)
    browser.maximize_window()
    browser.get(f"http://localhost:{port}")

    # Wait for the ui to load
    time.sleep(1)

    conn_input = browser.find_element(By.CSS_SELECTOR, "input[auto-id=connection_frame_conn_input]")
    conn_input.send_keys(Keys.CONTROL, "a", Keys.DELETE)
    conn_input.send_keys(conn_string)

    time.sleep(1)

    browser.find_element(By.CSS_SELECTOR, "button[auto-id=settings_tab_key_button]").click()
    conn_button = browser.find_element(By.CSS_SELECTOR, "button[auto-id=connection_frame_conn_button]")
    conn_button.click()

    global ENCRYPTION_KEY  # pylint: disable=global-statement
    ENCRYPTION_KEY = browser.find_element(By.CSS_SELECTOR, "input[auto-id=connection_frame_key_input]").get_attribute("value")

    # Wait for the async _connect() to finish: the Connect button is
    # disabled by _set_state(True) after a successful connect.
    WebDriverWait(browser, 5).until(lambda _: conn_button.get_attribute("disabled") is not None)

    return browser, proc


def _wait_for_server(port: int, proc: subprocess.Popen) -> None:
    """Block until the Orchestrator server accepts connections on the given port.

    Args:
        port: The port the server is expected to listen on.
        proc: The Popen handle of the server process.

    Raises:
        RuntimeError: If the server process exits or doesn't start listening in time.
    """
    deadline = time.monotonic() + SERVER_START_TIMEOUT
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"Orchestrator process exited with code {proc.returncode} before the server started.")
        try:
            with socket.create_connection(("localhost", port), timeout=1):
                return
        except OSError:
            time.sleep(0.2)

    raise RuntimeError(f"Orchestrator server didn't start listening on port {port} within {SERVER_START_TIMEOUT} seconds.")


def refresh_ui(browser: webdriver.Chrome):
    """Press the refresh button."""
    browser.find_element(By.CSS_SELECTOR, "[auto-id=refresh_button").click()
    time.sleep(0.5)


def monkey_patch_send_keys():
    """Monkey patch the WebElement.send_keys function with a
    slower version. This works better with NiceGui elements.
    """
    old_send_keys = WebElement.send_keys

    def send_slow_keys(element: WebElement, *value: str | list):
        """Send keys to an element one at a time.
        If "value" is a list fall back to the default behavior.
        """
        if len(value) == 1 and isinstance(value[0], str):
            for c in value[0]:
                old_send_keys(element, c)
        else:
            old_send_keys(element, value)

    WebElement.send_keys = send_slow_keys


monkey_patch_send_keys()


def get_table_data(browser: webdriver.Chrome, auto_id: str) -> list[list[str]]:
    """Get the data from a table.

    Args:
        browser: The browser object to perform the action.
        auto_id: The automation id of the table.

    Returns:
        A 2D list of strings of all the data in the table.
    """
    table = browser.find_element(By.CSS_SELECTOR, f"[auto-id={auto_id}]")
    rows = table.find_element(By.TAG_NAME, "tbody").find_elements(By.TAG_NAME, "tr")

    data = []
    for row in rows:
        fields = row.find_elements(By.TAG_NAME, "td")
        data.append([f.text for f in fields])

    return data


def click_table_row(browser: webdriver.Chrome, auto_id: str, index: int):
    """Click a row in a table.

    Args:
        browser: The browser to perform the action.
        auto_id: The automation id of the table.
        index: The 0-based index of the row to click.
    """
    table = browser.find_element(By.CSS_SELECTOR, f"[auto-id={auto_id}]")
    rows = table.find_element(By.TAG_NAME, "tbody").find_elements(By.TAG_NAME, "tr")
    rows[index].click()
    time.sleep(0.5)


def screenshot_on_error(test_func: Callable) -> Callable:
    """A decorator that can be used on test functions to take a Selenium screenshot on errors.
    The unittest class must have a instance variable called "browser" which is the Selenium webdriver.

    Args:
        test_func: The test function to decorate.
    """
    def wrapper(*args, **kwargs):
        browser: webdriver.Chrome = args[0].browser

        try:
            test_func(*args, **kwargs)
        except Exception:
            folder = Path("error_screenshots")
            folder.mkdir(exist_ok=True)
            path = folder / Path(f"{test_func.__name__}.png")
            browser.save_screenshot(str(path))
            raise

    return wrapper
