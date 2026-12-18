# FILE:        e2e/test_cover_flow.py
# PURPOSE:     Selenium end-to-end test for the full cover flow: employee confirms duties,
#              manager proposes cover (replay), R4 blocks unknown hours and overload, manager
#              reassigns and updates spare hours, approves and locks the plan, and HR reads
#              the locked plan and audit log without approval controls (R9).
# OWNER:       Nazha (Rules & Quality)
# DEPENDS ON:  e2e/conftest.py, frontend/src/pages/CasePage.tsx,
#              frontend/src/components/{CoverPanel,DutyControls,AuditPanel}.tsx,
#              backend/app/seed.py, backend/app/ai/fixtures/cover/recorded_cover.json
# USED BY:     Local E2E verification (`python -m pytest e2e -v`)
# STATUS:      REAL
# DATA:        Synthetic demo accounts only (u-nusrat, u-shirin, u-farhana, u-tania, u-rafiq).
# AI NOTE:     Uses the data-testid hooks in CasePage, CoverPanel, DutyControls and AuditPanel.

from __future__ import annotations

import sys

from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def _scroll_into_view(driver: WebDriver, element: WebElement) -> WebElement:
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});",
        element,
    )
    return element


def _click(driver: WebDriver, wait: WebDriverWait, selector: str) -> None:
    element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
    _scroll_into_view(driver, element)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector))).click()


def _sign_in_as_demo(driver: WebDriver, base_url: str, user_id: str) -> None:
    wait = WebDriverWait(driver, 10)
    driver.get(f"{base_url}/sign-in")
    _click(driver, wait, f'[data-testid="demo-{user_id}"]')
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="signed-in-name"]')))


def _sign_out(driver: WebDriver) -> None:
    wait = WebDriverWait(driver, 10)
    _click(driver, wait, '[data-testid="sign-out"]')
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="sign-in-submit"]')))


def _is_absent(driver: WebDriver, selector: str) -> bool:
    driver.implicitly_wait(0)
    try:
        return len(driver.find_elements(By.CSS_SELECTOR, selector)) == 0
    finally:
        driver.implicitly_wait(2)


def _set_input_value(driver: WebDriver, element: WebElement, value: str) -> None:
    _scroll_into_view(driver, element)
    mod = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
    element.send_keys(mod, "a")
    element.send_keys(Keys.BACKSPACE)
    while element.get_attribute("value"):
        element.send_keys(Keys.BACKSPACE)
    element.send_keys(value)


def _wait_for_duty_patch(driver: WebDriver, wait: WebDriverWait, duty_id: str) -> None:
    wait.until(
        lambda d: d.execute_script(
            "return performance.getEntriesByType('resource').some("
            "e => e.name.includes(arguments[0]) && e.responseEnd > 0);",
            f"/api/cases/case-1/duties/{duty_id}",
        )
    )


def _confirm_duty(driver: WebDriver, wait: WebDriverWait, duty_id: str) -> None:
    driver.execute_script("performance.clearResourceTimings()")
    _click(driver, wait, f'[data-testid="confirm-{duty_id}"]')
    _wait_for_duty_patch(driver, wait, duty_id)
    wait.until(
        lambda d: not d.find_element(By.CSS_SELECTOR, f'[data-testid="confirm-{duty_id}"]').is_enabled()
        and d.find_element(By.CSS_SELECTOR, f'[data-testid="dismiss-{duty_id}"]').is_enabled()
    )


def _save_duty_hours(driver: WebDriver, wait: WebDriverWait, duty_id: str, hours: str) -> None:
    driver.execute_script("performance.clearResourceTimings()")
    field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'[data-testid="hours-{duty_id}"]')))
    _set_input_value(driver, field, hours)
    _click(driver, wait, f'[data-testid="save-hours-{duty_id}"]')
    _wait_for_duty_patch(driver, wait, duty_id)
    wait.until(lambda d: d.find_element(By.CSS_SELECTOR, f'[data-testid="save-hours-{duty_id}"]').is_enabled())


def _open_case_tab(driver: WebDriver, wait: WebDriverWait, base_url: str, stage: str) -> None:
    driver.get(f"{base_url}/cases/case-1")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="case-page"]')))
    _click(driver, wait, f'[data-testid="stage-tab-{stage}"]')


def test_full_cover_plan_flow_rules_lock_and_audit(driver: WebDriver, app_servers: str) -> None:
    """Exercise R3, R4, R9, replay label, reassignment, spare hours, locking, and audit log."""
    wait = WebDriverWait(
        driver,
        10,
        ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
    )

    # 1. Employee confirms both seeded duties and sees Cover tab without manager actions.
    _sign_in_as_demo(driver, app_servers, "u-nusrat")
    _open_case_tab(driver, wait, app_servers, "map")

    for duty_id in ("duty-1", "duty-2"):
        _confirm_duty(driver, wait, duty_id)

    _click(driver, wait, '[data-testid="stage-tab-cover"]')
    empty = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cover-empty"]')))
    assert "2 confirmed duties" in empty.text
    assert _is_absent(driver, '[data-testid="cover-propose"]')
    assert _is_absent(driver, '[data-testid="cover-approve"]')
    assert _is_absent(driver, '[data-testid="audit-panel"]')
    _sign_out(driver)

    # 2. Manager proposes cover before hours are known: replay badge shows, R3 passes, R4 fails.
    _sign_in_as_demo(driver, app_servers, "u-shirin")
    _open_case_tab(driver, wait, app_servers, "cover")

    _click(driver, wait, '[data-testid="cover-propose"]')
    mode = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cover-mode"]')))
    assert "Recorded suggestion (replay)" in mode.text

    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="assignment-duty-1"]')))
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="assignment-duty-2"]')))
    assert Select(driver.find_element(By.CSS_SELECTOR, '[data-testid="assignee-duty-1"]')).first_selected_option.get_attribute("value") == "u-tania"
    assert Select(driver.find_element(By.CSS_SELECTOR, '[data-testid="assignee-duty-2"]')).first_selected_option.get_attribute("value") == "u-rafiq"

    r3_rows = driver.find_elements(By.CSS_SELECTOR, '[data-testid="finding-R3"]')
    assert len(r3_rows) == 2 and all(r.get_attribute("data-ok") == "true" for r in r3_rows)
    r4_rows = driver.find_elements(By.CSS_SELECTOR, '[data-testid="finding-R4"]')
    assert len(r4_rows) == 2 and all(r.get_attribute("data-ok") == "false" and "unknown" in r.text for r in r4_rows)
    assert not driver.find_element(By.CSS_SELECTOR, '[data-testid="cover-approve"]').is_enabled()

    # 3. Manager sets weekly hours (4 + 3) on the Map tab: both R4 checks now pass.
    _click(driver, wait, '[data-testid="stage-tab-map"]')
    _save_duty_hours(driver, wait, "duty-1", "4")
    _save_duty_hours(driver, wait, "duty-2", "3")

    _click(driver, wait, '[data-testid="stage-tab-cover"]')
    wait.until(
        lambda d: len(rows := d.find_elements(By.CSS_SELECTOR, '[data-testid="finding-R4"]')) == 2
        and all(r.get_attribute("data-ok") == "true" for r in rows)
    )
    assert driver.find_element(By.CSS_SELECTOR, '[data-testid="cover-approve"]').is_enabled()

    # 4. Reassign duty-2 to Tania (4 + 3 = 7 > 6 spare): R4 blocks approval.
    assignee_2 = _scroll_into_view(driver, driver.find_element(By.CSS_SELECTOR, '[data-testid="assignee-duty-2"]'))
    Select(assignee_2).select_by_value("u-tania")
    wait.until(
        lambda d: any(
            r.get_attribute("data-ok") == "false" and "Tania Akter" in r.text and "7 hours" in r.text
            for r in d.find_elements(By.CSS_SELECTOR, '[data-testid="finding-R4"]')
        )
    )
    assert not driver.find_element(By.CSS_SELECTOR, '[data-testid="cover-approve"]').is_enabled()

    # 5. Update Tania's spare hours to 7 (exact boundary): R4 passes and approval unlocks.
    tania_spare = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="spare-u-tania"]')))
    _set_input_value(driver, tania_spare, "7")
    _click(driver, wait, '[data-testid="save-spare-u-tania"]')
    wait.until(
        lambda d: len(rows := d.find_elements(By.CSS_SELECTOR, '[data-testid="finding-R4"]')) == 1
        and rows[0].get_attribute("data-ok") == "true"
        and "7 spare hours" in rows[0].text
    )

    # 6. Manager approves: banner appears, controls lock, and audit log records every step.
    _click(driver, wait, '[data-testid="cover-approve"]')
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cover-approved"]')))
    assert _is_absent(driver, '[data-testid="assignee-duty-1"]')
    assert _is_absent(driver, '[data-testid="cover-approve"]')
    assert not driver.find_element(By.CSS_SELECTOR, '[data-testid="spare-u-tania"]').is_enabled()
    assert not driver.find_element(By.CSS_SELECTOR, '[data-testid="save-spare-u-tania"]').is_enabled()

    expected_actions = (
        "confirmed a duty",
        "stated the hours of a duty",
        "asked for a cover plan",
        "changed who holds a duty",
        "recorded spare hours",
        "approved the cover plan",
    )
    wait.until(
        lambda d: all(
            phrase in " ".join(el.text for el in d.find_elements(By.CSS_SELECTOR, '[data-testid="audit-item"]'))
            for phrase in expected_actions
        )
    )

    _click(driver, wait, '[data-testid="stage-tab-map"]')
    hours_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="hours-duty-1"]')))
    assert not hours_input.is_enabled()
    _sign_out(driver)

    # 7. HR sees the case advanced to Hold, reads the approved plan and audit log, and cannot approve (R9).
    _sign_in_as_demo(driver, app_servers, "u-farhana")
    driver.get(f"{app_servers}/cases/case-1")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="stage-not-built"]')))
    _click(driver, wait, '[data-testid="stage-tab-cover"]')
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cover-approved"]')))
    wait.until(
        lambda d: any(
            "approved the cover plan" in el.text
            for el in d.find_elements(By.CSS_SELECTOR, '[data-testid="audit-item"]')
        )
    )
    assert _is_absent(driver, '[data-testid="cover-approve"]')
    assert _is_absent(driver, '[data-testid="cover-propose"]')
    assert _is_absent(driver, '[data-testid="spare-u-tania"]')
