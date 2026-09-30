import pytest

from services.parser import read_text_file


def test_read_text_file(tmp_path):
    file_path = tmp_path / "test.txt"
    file_path.write_text(
        "Employees receive 21 days of annual leave.",
        encoding="utf-8",
    )

    result = read_text_file(str(file_path))

    assert result == (
        "Employees receive 21 days of annual leave."
    )


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        read_text_file("does-not-exist.txt")


def test_only_txt_files_are_supported(tmp_path):
    file_path = tmp_path / "document.pdf"
    file_path.write_text(
        "Some content",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        read_text_file(str(file_path))
