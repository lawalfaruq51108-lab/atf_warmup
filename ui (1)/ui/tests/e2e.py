# Browser test for the UI. Requires: pip install playwright && playwright install chromium
# Run your Django app on 127.0.0.1:8765 against a fresh DB (needs URL names from the UI README), then: python e2e.py
# Note: it signs up ama@example.com / kofi@example.com, so use a throwaway database.
import re, sys
from playwright.sync_api import sync_playwright, expect
B = "http://127.0.0.1:8765"
res = []
def check(name, cond, extra=""):
    res.append((name, bool(cond), extra)); print(("PASS " if cond else "FAIL ") + name + (f"  [{extra}]" if extra and not cond else ""))

with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, color_scheme="light")
    ctx.route(re.compile(r"fonts\.(googleapis|gstatic)\.com"), lambda r: r.abort())
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "fonts" not in m.text and "ERR_FAILED" not in m.text else None)

    # signed-out redirect
    pg.goto(B + "/lists/"); check("signed-out /lists/ redirects to login", "/login/" in pg.url)
    pg.screenshot(path="/home/claude/shots/01_login_mobile.png")

    # login wrong creds / empty
    pg.get_by_role("button", name="Log in").click()
    check("empty login shows field errors or alert", pg.locator(".field-error, .alert").count() > 0)
    pg.fill("#id_username", "nobody@x.com"); pg.fill("#id_password", "wrongpass1")
    pg.get_by_role("button", name="Log in").click()
    check("wrong login shows alert", pg.locator(".alert").is_visible())
    pg.screenshot(path="/home/claude/shots/02_login_error_mobile.png")

    # signup errors
    pg.get_by_role("link", name="Create an account").click()
    pg.get_by_role("button", name="Sign up").click()
    check("empty signup shows errors", pg.locator(".field-error").count() >= 2)
    pg.fill("#id_email", "ama@example.com"); pg.fill("#id_password1", "short"); pg.fill("#id_password2", "short")
    pg.get_by_role("button", name="Sign up").click()
    check("short password error shown", pg.locator(".field-error").count() >= 1)
    pg.screenshot(path="/home/claude/shots/03_signup_error_mobile.png")
    pg.fill("#id_password1", "correct-horse-9"); pg.fill("#id_password2", "correct-horse-9")
    pg.get_by_role("button", name="Sign up").click()
    pg.wait_for_url("**/lists/")
    check("signup lands on /lists/ signed in", "/lists/" in pg.url and pg.get_by_role("button", name="Log out").is_visible())
    check("empty state shown", pg.locator(".empty").is_visible())
    pg.screenshot(path="/home/claude/shots/04_lists_empty_mobile.png")

    # duplicate account (separate context)
    c2 = br.new_context(); c2.route(re.compile(r"fonts\."), lambda r: r.abort()); p2 = c2.new_page()
    p2.goto(B + "/signup/"); p2.fill("#id_email", "ama@example.com"); p2.fill("#id_password1", "correct-horse-9"); p2.fill("#id_password2", "correct-horse-9")
    p2.get_by_role("button", name="Sign up").click()
    check("duplicate signup shows error", p2.locator(".field-error").count() >= 1, p2.locator(".field-error").all_inner_texts().__str__())
    c2.close()

    # create lists
    pg.fill("#new-list", "Groceries"); pg.get_by_role("button", name="Create list").click()
    pg.fill("#new-list", "Weekend"); pg.get_by_role("button", name="Create list").click()
    check("two lists created", pg.locator(".row").count() == 2)
    pg.fill("#new-list", "   "); pg.get_by_role("button", name="Create list").click()
    check("blank list name rejected with message", pg.locator(".message-error").is_visible() and pg.locator(".row").count() == 2)

    # rename inline
    row = pg.locator(".row", has_text="Weekend")
    row.locator("summary", has_text="Rename").click()
    pg.wait_for_function("document.activeElement.matches('details.edit input')"); check("rename input focused on open", pg.evaluate("document.activeElement.id").startswith("rename-"))
    pg.keyboard.press("Escape"); check("Escape closes editor", row.locator("details").get_attribute("open") is None)
    row.locator("summary", has_text="Rename").click()
    pg.wait_for_function("document.activeElement.matches('details.edit input')")
    pg.keyboard.press("Control+A"); pg.keyboard.type("Saturday")
    with pg.expect_navigation(): pg.keyboard.press("Enter")
    check("rename persisted", pg.locator(".row", has_text="Saturday").count() == 1 and pg.locator(".row", has_text="Weekend").count() == 0)

    # open list, add items
    pg.locator(".row-link", has_text="Groceries").click()
    check("detail shows heading + Nothing open pill", pg.locator("h1").inner_text() == "Groceries" and "Nothing open" in pg.locator(".pill").inner_text())
    pg.screenshot(path="/home/claude/shots/05_detail_empty_mobile.png")
    for t in ["Bread", "Eggs", "Oat milk", "Coffee beans"]:
        pg.fill("#new-item", t); pg.get_by_role("button", name="Add", exact=True).click()
    check("4 items added, pill says 4 open", pg.locator(".item").count() == 4 and pg.locator(".pill").inner_text().strip() == "4 open")

    # toggle (JS delayed submit)
    cb = pg.get_by_role("checkbox", name="Bread")
    cb.click()
    check("optimistic: aria-checked + is-done set immediately", cb.get_attribute("aria-checked") == "true" and pg.locator(".item.is-done").count() == 1)
    pg.wait_for_load_state(); pg.wait_for_timeout(400)
    check("toggle persisted, 3 open", pg.locator(".pill").inner_text().strip() == "3 open")
    items = pg.locator(".item-text").all_inner_texts()
    check("done item sorted to bottom", items[-1] == "Bread", str(items))
    check("Completed divider rendered", pg.locator(".divider").count() == 1)
    td = pg.locator(".item.is-done .item-text").evaluate("e => getComputedStyle(e).textDecorationLine")
    check("done item has strikethrough", "line-through" in td)
    pg.screenshot(path="/home/claude/shots/06_detail_mixed_mobile.png")
    # untick
    pg.get_by_role("checkbox", name="Bread").click(); pg.wait_for_timeout(600)
    check("untick works, 4 open, no divider", pg.locator(".pill").inner_text().strip() == "4 open" and pg.locator(".divider").count() == 0)
    # keyboard toggle
    pg.get_by_role("checkbox", name="Eggs").focus(); pg.keyboard.press("Space"); pg.wait_for_timeout(600)
    check("keyboard Space toggles item", pg.locator(".item.is-done .item-text").inner_text() == "Eggs")

    # edit item
    pg.locator(".item", has_text="Oat milk").locator("summary").click()
    pg.wait_for_function("document.activeElement.matches('details.edit input')")
    pg.keyboard.press("Control+A"); pg.keyboard.type("Oat milk (barista)")
    with pg.expect_navigation(): pg.keyboard.press("Enter")
    check("edit item persisted", pg.locator(".item-text", has_text="Oat milk (barista)").count() == 1)
    # xss text
    pg.fill("#new-item", "<script>alert(1)</script>"); pg.get_by_role("button", name="Add", exact=True).click()
    check("HTML in item rendered as text", pg.locator(".item-text", has_text="<script>alert(1)</script>").count() == 1)
    # long unbroken word, horizontal overflow
    pg.fill("#new-item", "x" * 120); pg.get_by_role("button", name="Add", exact=True).click()
    pg.wait_for_selector(".item-text:has-text('xxxxxxxxxxxxxxxxxxxx')"); pg.wait_for_load_state("load")
    ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("no horizontal overflow with long text @390", ov <= 0, str(ov) + " " + str(pg.evaluate("""()=>{const W=document.documentElement.clientWidth;return [...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>W+1).slice(0,6).map(e=>e.tagName+'.'+e.className+' right='+Math.round(e.getBoundingClientRect().right))}""")))
    # delete item
    pg.locator(".item", has_text="Coffee beans").get_by_role("button", name="Delete").click(); pg.wait_for_load_state()
    check("item deleted", pg.locator(".item-text", has_text="Coffee beans").count() == 0)

    # overview counts
    pg.get_by_role("link", name="All lists").click()
    gro = pg.locator(".row", has_text="Groceries").locator(".pill").inner_text().strip()
    sat = pg.locator(".row", has_text="Saturday").locator(".pill").inner_text().strip()
    check("overview open counts right", gro == "4 open" and "Nothing open" in sat, f"{gro} | {sat}")
    pg.screenshot(path="/home/claude/shots/07_lists_mobile.png", full_page=True)

    # delete confirm
    pg.locator(".row", has_text="Saturday").get_by_role("link", name="Delete").click()
    check("confirm page names list", "Delete “Saturday”?" in pg.locator("h1").inner_text())
    pg.screenshot(path="/home/claude/shots/08_confirm_mobile.png")
    pg.get_by_role("link", name="Keep list").click(); check("Keep list cancels", pg.locator("h1").inner_text() == "Saturday")
    pg.goto(B + "/lists/"); pg.locator(".row", has_text="Saturday").get_by_role("link", name="Delete").click()
    pg.get_by_role("button", name="Delete list").click(); pg.wait_for_load_state()
    check("confirmed delete removes list + success message", pg.locator(".row").count() == 1 and pg.locator(".message-success").is_visible())

    # persistence + logout
    pg.reload(); check("session persists on refresh", pg.get_by_role("button", name="Log out").is_visible())
    pg.get_by_role("button", name="Log out").click(); pg.wait_for_load_state()
    pg.goto(B + "/lists/"); check("after logout /lists/ redirects", "/login/" in pg.url)

    # other user can't see
    pg.goto(B + "/signup/"); pg.fill("#id_email", "kofi@example.com"); pg.fill("#id_password1", "another-pass-77"); pg.fill("#id_password2", "another-pass-77")
    pg.get_by_role("button", name="Sign up").click(); pg.wait_for_url("**/lists/")
    check("second user sees none of first user's lists", pg.locator(".empty").is_visible())

    # sample content for screenshots: login as ama, desktop + dark + 360
    for w, h, scheme, tag in [(1280, 800, "light", "desktop"), (1280, 800, "dark", "desktop_dark"), (360, 740, "light", "360")]:
        c = br.new_context(viewport={"width": w, "height": h}, color_scheme=scheme, device_scale_factor=1.5)
        c.route(re.compile(r"fonts\."), lambda r: r.abort()); q = c.new_page()
        q.goto(B + "/login/"); q.screenshot(path=f"/home/claude/shots/10_login_{tag}.png")
        q.fill("#id_username", "ama@example.com"); q.fill("#id_password", "correct-horse-9"); q.get_by_role("button", name="Log in").click(); q.wait_for_url("**/lists/")
        q.screenshot(path=f"/home/claude/shots/11_lists_{tag}.png")
        q.locator(".row-link").first.click(); q.wait_for_load_state()
        ov = q.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(f"no horizontal overflow @{w}", ov <= 0, str(ov))
        q.screenshot(path=f"/home/claude/shots/12_detail_{tag}.png", full_page=True)
        # tap target sizes
        small = q.evaluate("""() => [...document.querySelectorAll('button, a.btn, a.link-btn, summary, .check, .row-link, input:not([type=hidden])')].map(e=>{const r=e.getBoundingClientRect();return [e.className||e.tagName, Math.round(r.height)]}).filter(x=>x[1]<40)""")
        if w == 360: check("all interactive elements >= 40px tall @360", not small, str(small))
        c.close()
    check("no JS errors", not errors, str(errors))
    br.close()
fails = [r for r in res if not r[1]]
print(f"\n{len(res)-len(fails)}/{len(res)} passed")
sys.exit(1 if fails else 0)
