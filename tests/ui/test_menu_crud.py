import re
import time
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage


def test_it04_admin_menu_crud(page: Page, onyum_url: str, admin_credentials, dummy_image_path: str):
    email, password = admin_credentials
    menu_name = f"Menu UI Test {int(time.time())}"

    # 1. Login admin
    login_page = LoginPage(page, onyum_url)
    login_page.goto()
    login_page.login(email, password)
    expect(page).not_to_have_url(re.compile(r"/login$"))

    # 2. Tambah menu baru di /menu/create (sesuaikan nama input dengan codegen)
    page.goto(f"{onyum_url}/menu/create")
    page.locator('input[name="name"]').fill(menu_name)
    page.locator('input[name="price"]').fill("25000")
    # Jika ada textarea deskripsi / select kategori / input file gambar, sesuaikan:
    # page.locator('input[type="file"]').set_input_files(dummy_image_path)
    page.get_by_role("button", name=re.compile("Save|Create|Tambah|Simpan", re.I)).click()

    # 3. Verifikasi menu langsung tampil di katalog publik /menu/show
    page.goto(f"{onyum_url}/menu/show")
    expect(page.get_by_text(menu_name)).to_be_visible()

    # 4. Hapus menu tersebut dari halaman admin /menu
    page.goto(f"{onyum_url}/menu")
    row = page.locator("tr", has_text=menu_name)
    # Tangani jika tombol delete menampilkan dialog confirm() JavaScript
    page.once("dialog", lambda dialog: dialog.accept())
    row.get_by_role("button", name=re.compile("Delete|Hapus", re.I)).click()

    # 5. Pastikan data sudah hilang lagi dari /menu/show
    page.goto(f"{onyum_url}/menu/show")
    expect(page.get_by_text(menu_name)).not_to_be_visible()