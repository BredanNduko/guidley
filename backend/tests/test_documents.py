from fastapi.testclient import TestClient

from main import app
from routes import documents

client = TestClient(app)


def test_list_documents():
    response = client.get("/documents/")

    assert response.status_code == 200

    data = response.json()

    assert "documents" in data
    assert "count" in data


def test_upload_empty_file():
    response = client.post(
        "/documents/",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty"


def test_upload_wrong_file_type():
    response = client.post(
        "/documents/",
        files={
            "file": (
                "document.pdf",
                b"some content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert "Only .txt files are supported" in response.json()["detail"]