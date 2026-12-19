import re
import time
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage


def test_it02_register_logout_login(page: Page, onyum_url: str):
    unique = int(time.time())
    test_email = f"uitest_{unique}@example.com"
    test_pass = "PasswordUji123!"

    # 1. Register akun baru (sesuaikan locator/field dengan hasil codegen /register)
    page.goto(f"{onyum_url}/register")
    page.locator('input[name="name"]').fill(f"User UI {unique}")
    page.locator('input[name="email"]').fill(test_email)
    # Jika form meminta phone_number, isi di sini:
    # page.locator('input[name="phone_number"]').fill("081234567890")
    page.locator('input[name="password"]').fill(test_pass)
    page.locator('input[name="password_confirmation"]').fill(test_pass)
    page.get_by_role("button", name=re.compile("Register", re.I)).click()
    expect(page).not_to_have_url(re.compile(r"/register$"))

    # 2. Jika register otomatis login, klik tombol Logout; jika diarahkan ke /login, login dulu baru logout
    if "/login" in page.url:
        LoginPage(page, onyum_url).login(test_email, test_pass)
        expect(page).not_to_have_url(re.compile(r"/login$"))

    page.get_by_role("button", name=re.compile("Logout", re.I)).click()
    expect(page).to_have_url(re.compile(r"(/|/login)$"))

    # 3. Login kembali memakai akun yang baru terdaftar
    login_page = LoginPage(page, onyum_url)
    login_page.goto()
    login_page.login(test_email, test_pass)
    expect(page).not_to_have_url(re.compile(r"/login$"))


def test_it03_customer_blocked_from_admin(page: Page, onyum_url: str):
    # Gunakan akun customer hasil register baru atau akun customer dari seeder
    unique = int(time.time())
    email = f"rolecheck_{unique}@example.com"
    password = "PasswordUji123!"

    page.goto(f"{onyum_url}/register")
    page.locator('input[name="name"]').fill(f"Role Check {unique}")
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.locator('input[name="password_confirmation"]').fill(password)
    page.get_by_role("button", name=re.compile("Register", re.I)).click()

    if "/login" in page.url:
        LoginPage(page, onyum_url).login(email, password)

    # Coba akses paksa halaman /admin sebagai customer
    response = page.goto(f"{onyum_url}/admin")
    # Lolos jika ditolak (403/401) ATAU dialihkan keluar dari /admin
    is_blocked_status = response is not None and response.status in (401, 403)
    is_redirected_away = not re.search(r"/admin($|/)", page.url)
    assert is_blocked_status or is_redirected_away, (
        f"Customer masih bisa membuka /admin (status={response.status if response else None}, url={page.url})"
    )