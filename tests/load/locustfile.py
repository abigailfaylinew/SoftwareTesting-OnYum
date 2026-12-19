import re
from locust import HttpUser, task, between

# Cocokkan token CSRF Laravel (input @csrf Laravel 10/11/12 maupun meta tag)
CSRF_INPUT_RE = re.compile(r'name=["\']_token["\'][^>]*value=["\']([^"\']+)["\']')
CSRF_INPUT_ALT_RE = re.compile(r'value=["\']([^"\']+)["\'][^>]*name=["\']_token["\']')
CSRF_META_RE = re.compile(r'name=["\']csrf-token["\'][^>]*content=["\']([^"\']+)["\']')


def extract_csrf(html: str):
    match = (
        CSRF_INPUT_RE.search(html)
        or CSRF_INPUT_ALT_RE.search(html)
        or CSRF_META_RE.search(html)
    )
    return match.group(1) if match else None


def get_expect_200(client, path: str, name: str):
    with client.get(path, name=name, allow_redirects=False, catch_response=True) as res:
        if res.status_code == 200:
            res.success()
        elif res.status_code in (301, 302):
            location = res.headers.get("Location", "")
            res.failure(f"Redirect {res.status_code} ke {location} (cek auth/middleware)")
        else:
            res.failure(f"HTTP {res.status_code}")


def login_laravel(client, email: str, password: str) -> bool:
    with client.get(
        "/login", name="GET /login (CSRF)", allow_redirects=True, catch_response=True
    ) as form_res:
        if form_res.status_code != 200:
            form_res.failure(f"Gagal buka /login: HTTP {form_res.status_code}")
            return False
        token = extract_csrf(form_res.text)
        if not token:
            form_res.failure("CSRF _token tidak ditemukan di halaman /login")
            return False
        form_res.success()

    # Sesuaikan key "email" jika atribut name="..." di form login.blade.php berbeda (mis. "username")
    payload = {
        "_token": token,
        "email": email,
        "password": password,
    }
    with client.post(
        "/login", data=payload, name="POST /login", allow_redirects=True, catch_response=True
    ) as res:
        if res.status_code == 200 and "/login" not in res.url:
            res.success()
            return True
        res.failure(f"Login gagal (HTTP {res.status_code}, URL akhir: {res.url})")
        return False


class GuestUser(HttpUser):
    wait_time = between(1, 3)
    weight = 3

    @task(4)
    def view_home(self):
        get_expect_200(self.client, "/", "GET /")

    @task(4)
    def view_menu_show(self):
        get_expect_200(self.client, "/menu/show", "GET /menu/show")

    @task(2)
    def view_login(self):
        get_expect_200(self.client, "/login", "GET /login")

    @task(1)
    def view_register(self):
        get_expect_200(self.client, "/register", "GET /register")

#    @task(1)
#    def view_password_reset(self):
#        get_expect_200(self.client, "/password/reset", "GET /password/reset")

    @task(1)
    def health_check(self):
        get_expect_200(self.client, "/up", "GET /up")


class CustomerUser(HttpUser):
    # Ubah ke False setelah kredensial akun customer di database `onyum` diisi
    abstract = True
    wait_time = between(1, 3)
    weight = 2

    EMAIL = "customer@example.com"
    PASSWORD = "password"

    def on_start(self):
        self.logged_in = login_laravel(self.client, self.EMAIL, self.PASSWORD)

    @task(3)
    def view_home(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/", "GET / (customer)")

    @task(4)
    def view_menu_show(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/menu/show", "GET /menu/show (customer)")

    @task(3)
    def view_reservations(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/reservations", "GET /reservations")

    @task(2)
    def view_reservations_history(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/reservations/history", "GET /reservations/history")


    @task(1)
    def view_password_reset(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/password/reset", "GET /password/reset")
class AdminUser(HttpUser):
    # Ubah ke False setelah kredensial akun admin di database `onyum` diisi
    abstract = True
    wait_time = between(2, 4)
    weight = 1

    EMAIL = "admin@example.com"
    PASSWORD = "password"

    def on_start(self):
        self.logged_in = login_laravel(self.client, self.EMAIL, self.PASSWORD)

    @task(3)
    def view_admin_dashboard(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/admin", "GET /admin")

    @task(3)
    def view_reservation_confirmation(self):
        if not self.logged_in:
            return
        get_expect_200(
            self.client,
            "/admin/reservations/confirmation",
            "GET /admin/reservations/confirmation",
        )

    @task(2)
    def view_menu_index(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/menu", "GET /menu")

    @task(2)
    def view_tables_index(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/tables", "GET /tables")

    @task(2)
    def view_orders_index(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/orders", "GET /orders")

    @task(1)
    def view_orders_daily(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/orders/daily", "GET /orders/daily")

    @task(1)
    def view_orders_monthly(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/orders/monthly", "GET /orders/monthly")

    @task(1)
    def view_orders_yearly(self):
        if not self.logged_in:
            return
        get_expect_200(self.client, "/orders/yearly", "GET /orders/yearly")