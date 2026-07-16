# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

UI automation test suite for the **Sohu Mail** Android app (`com.sohu.mail.client.cordova`), built on Appium 2.x + Python unittest/pytest. Tests cover the mail detail module (32 use cases UC001–UC032): list navigation, content viewing, mark/delete, reply/forward, prev/next mail, AI assistant, and pull-to-refresh.

## Runtime prerequisites

- Appium server listening on `http://127.0.0.1:4723` (start separately, e.g. `appium` in another terminal).
- Android emulator/device reachable at `127.0.0.1:62001` (MuMu/Nox-style ADB port) running Android 12.
- Python 3.12 with `appium-python-client`, `selenium`, `pytest`, `pytest-html`.
- App launched with `noReset=True` — tests assume the account is already logged in. Do not reset app data between runs.

All capabilities are hard-coded in `base/sohu_mail_driver.py:7`. Edit there to retarget a different device/app.

## Commands

```powershell
# Run the full suite (unittest entry point in test_mail.py)
python test_mail.py

# Run via pytest (also picks up the HTML report plugin)
python -m pytest test_mail.py

# Generate HTML report (this is how 测试报告.html was produced)
python -m pytest test_mail.py --html=测试报告.html --self-contained-html

# Single use case
python -m pytest test_mail.py::TestSohuMailDetail::test_UC001_mail_item_click_normal
python -m unittest test_mail.TestSohuMailDetail.test_UC001_mail_item_click_normal

# Re-run only the failures from the last run
python -m pytest test_mail.py --lf

# Smoke-check the driver alone (launches the app, waits for Enter, quits)
python base/sohu_mail_driver.py
```

`unittest.main(verbosity=2)` is wired into `test_mail.py:405`, so `python test_mail.py` runs all cases without pytest.

## Architecture

Three-layer Page Object Model:

1. **`base/`** — driver layer. `sohu_mail_driver.get_mail_driver()` builds the `UiAutomator2Options`, connects to Appium, sets a 10s implicit wait, returns the driver. `base/__init__.py` re-exports `get_mail_driver`.
2. **`pages/`** — page objects. Each class takes the driver in its constructor, builds a `WebDriverWait(self.driver, 10)`, declares all element locators as `(AppiumBy, value)` tuples at the top of `__init__`, then exposes plain action methods (`click_*`, `wait_*`, `input_*`) that internally wait-then-act. `pages/__init__.py` re-exports `InboxPage` and `MailDetailPage`.
3. **`test_mail.py`** — single `unittest.TestCase` subclass `TestSohuMailDetail`. `setUp` calls `get_mail_driver()` and instantiates both page objects; `tearDown` calls `self.driver.quit()` (full app restart per case). Each `test_UC0xx_*` method drives the pages via `self.inbox.*` / `self.detail.*` and prints a Chinese-language pass line that pytest-html captures into the report.

### Quirks that span multiple files

These are non-obvious from reading any single file and will trip you up when editing tests:

- **Method/locator misplacement.** `test_mail.py` calls `self.detail.click_reply_btn()`, `click_forward_btn`, `click_more_btn`, `click_menu_item`, `click_prev_mail`, `click_next_mail`, `click_ai_entry`, `input_ai_text`, `copy_ai_content`, `wait_edit_page_load` on the `MailDetailPage` instance, and reads `self.detail.menu_item_loc` — but **all of those are defined on `InboxPage` in `pages/inbox_page.py`, not on `MailDetailPage`** (`pages/mail_detail.py` only has `click_mail_list_item`, `click_back_btn`, `click_attachment`, `scroll_long_text`, `wait_detail_page_loaded`). The suite currently runs only because the use cases around those calls don't always reach the assertion. If you add or modify a detail-page use case, expect to either move methods from `InboxPage` to `MailDetailPage` or update the call sites — confirm which side the method actually lives on before editing.
- **`self.wait` is not on the TestCase.** `test_mail.py:133, 230, 373` use `self.wait.until(...)` directly inside test methods, but `TestSohuMailDetail` never defines `self.wait` — only the page objects do. Those three cases (UC013, UC020, UC030) will fail with `AttributeError` unless a `self.wait` is added to `setUp`.
- **Locators reused across unrelated popups.** `inbox.delete_confirm_loc` (`//*[@text='确认']`) is also used in UC030 to detect the "unsaved content" prompt, and `inbox.menu_item_loc` is a generic placeholder. Don't assume a locator named for one popup only matches that popup.
- **Root `_init_.py` is misspelled.** The file at the project root is literally `_init_.py` (single underscores), not `__init__.py`. It is empty. Treat the project root as a plain script directory, not a package — invoke tests from the project root so `from base import ...` and `from pages import ...` resolve.
- **Appium 2.x API calls that don't exist on the driver.** `inbox_page.py:176` calls `self.driver.click_and_hold(...)` and `inbox_page.py:181` calls `self.driver.actions...` — neither is a real Appium driver method. These will raise at runtime; the corresponding cases (UC028, UC031/UC032) need real `ActionChains`/`W3CActions` sequences to pass.
- **One XPath is malformed.** `inbox_page.py:22` `write_mail_btn_loc` ends with `[@text='compose']]` (extra `]`). Fix before relying on `click_write_mail_btn`.

When a test fails, check whether the failure is in the page-object method existence, the locator, or the Appium API used — not just the assertion.

## Writing new use cases

Follow the existing pattern in `test_mail.py`:
1. Add a `test_UC0xx_*` method to `TestSohuMailDetail`.
2. Drive the app only through `self.inbox.*` and `self.detail.*` — never call `self.driver.find_element` directly in the test.
3. If the action doesn't exist on the appropriate page object, add it there (and check the "misplacement" quirk above to decide *which* class it belongs to).
4. End with a `print("UCxxx执行通过：...")` line so pytest-html captures the result.
