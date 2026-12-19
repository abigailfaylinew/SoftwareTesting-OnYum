import os
from pathlib import Path
import pytest

BASE_URL = "http://localhost/UAS-WFD-OnYum/UAS-WFD-OnYum-main/public"


@pytest.fixture(scope="session")
def onyum_url():
    return BASE_URL


@pytest.fixture(scope="session")
def admin_credentials():
    # Bisa set lewat CMD: set ONYUM_ADMIN_PASSWORD=password_dari_UserSeeder
    email = os.getenv("ONYUM_ADMIN_EMAIL", "admin@gmail.com")
    password = os.getenv("ONYUM_ADMIN_PASSWORD", "")
    assert password, "Set ONYUM_ADMIN_PASSWORD terlebih dahulu sesuai UserSeeder.php"
    return email, password


@pytest.fixture(scope="session")
def dummy_image_path():
    return str(Path(__file__).parent / "fixtures" / "bukti_dummy.png")