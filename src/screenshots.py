def main() -> None:
    from playwright.sync_api import sync_playwright
    from pathlib import Path

    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome")
        page = browser.new_page(
            viewport={"width": 1500, "height": 900}, device_scale_factor=1.5
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("https://**/*", lambda route: route.abort())
        page.goto(Path("dashboard/retail_dashboard.html").resolve().as_uri())
        for i, name in enumerate(["sales", "customers", "promotions"]):
            page.locator("header button").nth(i).click()
            page.wait_for_timeout(700)
            assert page.locator("main:visible .js-plotly-plot").count() >= 5
            page.screenshot(path=f"dashboard/{name}.png", full_page=True)
        page.select_option("select", "Type A")
        assert page.locator("main:visible .scatterlayer .trace").count() == 1
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
