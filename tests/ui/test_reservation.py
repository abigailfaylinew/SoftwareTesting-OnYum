import re
from playwright.sync_api import Browser, expect
from pages.login_page import LoginPage


def test_it05_reservation_end_to_end(
    browser: Browser,
    onyum_url: str,
    admin_credentials,
    dummy_image_path: str,
):
    admin_email, admin_password = admin_credentials

    # Konteks 1: Customer | Konteks 2: Admin (cookie/session terpisah)
    customer_ctx = browser.new_context()
    admin_ctx = browser.new_context()
    try:
        cust_page = customer_ctx.new_page()
        adm_page = admin_ctx.new_page()

        # 1. Login customer (pakai akun customer yang sudah ada di DB)
        cust_login = LoginPage(cust_page, onyum_url)
        cust_login.goto()
        cust_login.login("customer@example.com", "PasswordCustomer123!")

        # 2. Customer buat reservasi di /reservations (sesuaikan locator dengan codegen)
        cust_page.goto(f"{onyum_url}/reservations")
        # ... pilih tanggal, jam, meja, menu, lalu submit form reservasi ...

        # 3. Upload bukti pembayaran & cek masuk ke /reservations/history
        cust_page.locator('input[type="file"]').set_input_files(dummy_image_path)
        cust_page.get_by_role("button", name=re.compile("Upload|Kirim|Submit", re.I)).click()
        cust_page.goto(f"{onyum_url}/reservations/history")
        expect(cust_page.get_by_text(re.compile("Pending|Menunggu", re.I)).first).to_be_visible()

        # 4. Admin login di tab/konteks kedua -> confirm -> finish
        adm_login = LoginPage(adm_page, onyum_url)
        adm_login.goto()
        adm_login.login(admin_email, admin_password)

        adm_page.goto(f"{onyum_url}/admin/reservations/confirmation")
        # Pilih baris reservasi terbaru (sesuaikan filter teks nama customer / waktu)
        target_row = adm_page.locator("tr").last
        target_row.get_by_role("button", name=re.compile("Confirm", re.I)).click()
        target_row.get_by_role("button", name=re.compile("Finish", re.I)).click()

        # 5. Customer refresh riwayat -> status sudah berubah
        cust_page.reload()
        expect(cust_page.get_by_text(re.compile("Finished|Selesai|Completed", re.I)).first).to_be_visible()

        # 6. Admin cek laporan harian /orders/daily terbarui
        adm_page.goto(f"{onyum_url}/orders/daily")
        expect(adm_page.get_by_text("no order", exact=False)).not_to_be_visible()
    finally:
        customer_ctx.close()
        admin_ctx.close()