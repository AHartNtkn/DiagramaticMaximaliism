#!/usr/bin/env python3
"""Exercise the actual standalone matrix figure with Chromium and Playwright.

Requires Playwright and a Chromium installation. The native checker itself,
`transfer-verify.py`, uses only the Python standard library.
"""

from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("native_checker", ROOT / "transfer-verify.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def main():
    errors = []
    outcomes = {}
    with sync_playwright() as p:
        executable = shutil.which("chromium") or shutil.which("google-chrome")
        kwargs = {"headless": True, "args": ["--no-sandbox"]}
        if executable:
            kwargs["executable_path"] = executable
        browser = p.chromium.launch(**kwargs)
        page = browser.new_page(viewport={"width": 1240, "height": 1050}, device_scale_factor=1)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((ROOT / "transfer.html").as_uri(), wait_until="load")
        page.wait_for_function("typeof window.TransferAPI === 'object'")

        def state():
            result = page.evaluate("TransferAPI.state()")
            checker.native_check(result["matrix"], "a <= d" in result["brief"])
            return result

        def position(x, y):
            box = page.locator("#figure").bounding_box()
            return box["x"] + x * box["width"] / 640, box["y"] + y * box["height"] / 480

        def click_svg(x, y):
            page.mouse.click(*position(x, y))

        initial = state()
        assert initial["matrix"] == [["1", "0"], ["0", "2"]]
        all_states = page.evaluate("TransferAPI.samples().map(s => ({s, m:TransferAPI.decode(s)}))")
        assert len(all_states) == 480
        for item in all_states:
            m = item["m"]
            a, b, d = checker.native_check([[m["a"], m["b"]], [m["b"], m["d"]]])
            assert F(m["u"]) == a - d and F(m["v"]) == 2 * b
        outcomes["browser_states_checked_against_native_equations"] = len(all_states)

        # Actual drag: the preview updates, but the native state commits on release.
        page.mouse.move(*position(150, 240))
        page.mouse.down()
        page.mouse.move(*position(218, 104), steps=10)
        assert state()["matrix"] == initial["matrix"]
        assert "Preview" in page.locator("#stateLabel").inner_text()
        page.mouse.up()
        left = state()
        a, b, d = checker.native_check(left["matrix"])
        assert b == F(2, 5) and a < d
        outcomes["left_target_from_pointer_drag"] = left["matrix"]

        click_svg(422, 104)
        right = state()
        a, b, d = checker.native_check(right["matrix"])
        assert b == F(2, 5) and a > d
        assert right["lastCommitPath"]["rule"] == "two linear t paths through top seam"
        outcomes["right_target_from_pointer_click"] = right["matrix"]
        assert left["matrix"] != right["matrix"]

        # A second native start and action, selected geometrically without target lookup.
        click_svg(430, 360)
        second_start = state()
        assert F(second_start["matrix"][0][1]) < 0
        click_svg(180, 330)
        second_result = state()
        assert second_result["matrix"] != second_start["matrix"]
        outcomes["second_start"] = second_start["matrix"]
        outcomes["second_action"] = second_result["matrix"]

        page.locator("#mode").select_option("left")
        restricted_initial = state()
        assert restricted_initial["matrix"] == initial["matrix"]
        click_svg(422, 104)
        assert state()["matrix"] == restricted_initial["matrix"]
        assert "Refused" in page.locator("#eventStatus").inner_text()
        assert page.evaluate("TransferAPI.samples().length") == 241
        click_svg(218, 104)
        assert state()["matrix"] == left["matrix"]
        outcomes["restricted_right_branch_rejected"] = True

        before_request = state()["matrix"]
        page.locator("#target").fill("3/5")
        page.locator("#applyTarget").click()
        assert "Impossible in the native family" in page.locator("#taskStatus").inner_text()
        assert state()["matrix"] == before_request
        page.locator("#target").fill("1/4")
        page.locator("#applyTarget").click()
        assert "no exact snap point" in page.locator("#taskStatus").inner_text()
        assert state()["matrix"] == before_request
        outcomes["impossible_and_resolution_limited_targets_distinguished"] = True

        # Releasing a drag over a forbidden region must not commit a stale preview.
        page.locator("#reset").click()
        page.mouse.move(*position(150, 240))
        page.mouse.down()
        page.mouse.move(*position(218, 104), steps=4)
        page.mouse.move(*position(422, 104), steps=4)
        page.mouse.up()
        assert state()["matrix"] == initial["matrix"]
        outcomes["invalid_release_keeps_committed_state"] = True

        # Exact boundary checks and a keyboard operation.
        page.evaluate("TransferAPI.commit({s:-1,k:120})")
        before = state()["matrix"]
        page.locator("#figure").focus()
        page.keyboard.press("ArrowLeft")
        assert "Boundary" in page.locator("#eventStatus").inner_text()
        assert state()["matrix"] == before
        page.locator("#mode").select_option("full")
        page.locator("#figure").focus()
        page.keyboard.press("ArrowRight")
        assert state()["matrix"] == initial["matrix"]
        page.keyboard.press("Enter")
        assert state()["matrix"] != initial["matrix"]
        page.locator("#undo").click()
        assert state()["matrix"] == initial["matrix"]
        outcomes["keyboard_boundary_commit_and_undo"] = True

        page.evaluate("TransferAPI.setTarget('2/5'); TransferAPI.reset()")
        page.screenshot(path=str(ROOT / "transfer-initial.png"), full_page=True)
        assert not errors, errors
        browser.close()
    result = {"result": "PASS", "page_errors": errors, "outcomes": outcomes}
    (ROOT / "transfer-browser-results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
