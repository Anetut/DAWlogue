import pytest

from redawnance.core.size_format import describe_size


@pytest.mark.parametrize(
    ("size_bytes", "shown"),
    [
        pytest.param(0, "0 B", id="nothing"),
        pytest.param(900, "900 B", id="bytes"),
        pytest.param(1536, "1.5 KB", id="a decimal below ten"),
        pytest.param(12 * 1024**2, "12 MB", id="whole from ten"),
        pytest.param(int(30.2 * 1024**3), "30 GB", id="gigabytes"),
        pytest.param(5 * 1024**5, "5120 TB", id="no unit past TB"),
    ],
)
def test_a_size_reads_as_the_window_shows_it(size_bytes: int, shown: str) -> None:
    assert describe_size(size_bytes) == shown
