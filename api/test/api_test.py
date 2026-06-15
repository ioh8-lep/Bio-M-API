import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from api.app_src.endpoints import app

client = TestClient(app)

BASE_DIR = Path(__file__).parent
IMGS_path = Path(__file__).parent.parent / "test_imgs"


def test_register():
    with open(IMGS_path / "amylee1.jpg", "rb") as f:
        response = client.put("/register/al", files={"user_img": f})
    print(response.status_code)
    print(response.json())
    assert response.status_code == 200
    assert response.json()["Status"] == "upload success"


def test_verify():
    with open(IMGS_path / "amylee2.jpg", "rb") as f:
        response = client.post("/verify/imanh", files={"user_img": f})
    print(response.status_code)
    print(response.json())

    assert response.status_code == 200
    assert response.json()["Status"] == "valid"


def test_bad_register():
    with open(IMGS_path / "selenagomez_x_theweeknd.jpg", "rb") as f:
        response = client.put("/register/two-people", files={"user_img": f})
    print(response.status_code)
    print(response.json())

    assert response.status_code == 400
    assert response.json()["detail"] == "Multiple faces in image"


def test_mismatch():
    with open(IMGS_path / "drake1.jpg", "rb") as f:
        registration_response = client.put("/register/dr", files={"user_img": f})
    with open(IMGS_path / "kendrick_lamar.jpg", "rb") as f:
        verify_response = client.post("/verify/dr", files={"user_img": f})

    print(verify_response.status_code)
    print(verify_response.json())

    assert verify_response.status_code == 200
    assert verify_response.json()["Status"] == "invalid"


def clear_database():
    subprocess.Popen(["rm", IMGS_path.parent / "database/users.db"])


def main():
    test_register()
    test_verify()
    test_bad_register()
    test_mismatch()
    clear_database()


if __name__ == "__main__":
    main()


