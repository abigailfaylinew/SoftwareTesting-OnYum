import re
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage

# Ganti password sesuai isi database\seeders\UserSeeder.php Anda
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "ISI_PASSWORD_ADMIN"


def test_home_loads_and_links_to_menu(page: Page, onyum_url: str):
    page.goto(f"{onyum_url}/")
    expect(page).to_have_title(re.compile("OnYum"))
    expect(page.get_by_role("heading", name="OnYum! Restaurant")).to_be_visible()

    page.get_by_role("link", name="Digital Menu").click()
    expect(page).to_have_url(re.compile(r"/menu/show$"))


def test_menu_page_displays_data_from_database(page: Page, onyum_url: str):
    page.goto(f"{onyum_url}/menu/show")
    expect(page.get_by_text("no menu found", exact=False)).not_to_be_visible()


def test_guest_redirected_from_protected_routes(page: Page, onyum_url: str):
    page.goto(f"{onyum_url}/admin")
    expect(page).to_have_url(re.compile(r"/login$"))

    page.goto(f"{onyum_url}/password/reset")
    expect(page).to_have_url(re.compile(r"/login$"))


def test_admin_login_invalid_password(page: Page, onyum_url: str):
    login_page = LoginPage(page, onyum_url)
    login_page.goto()
    login_page.login(ADMIN_EMAIL, "password_salah_123")

    # Pastikan tetap tertahan di halaman login (bukan masuk ke /admin)
    expect(page).to_have_url(re.compile(r"/login$"))


def test_admin_login_success(page: Page, onyum_url: str):
    login_page = LoginPage(page, onyum_url)
    login_page.goto()
    login_page.login(ADMIN_EMAIL, ADMIN_PASSWORD)

    expect(page).not_to_have_url(re.compile(r"/login$"))