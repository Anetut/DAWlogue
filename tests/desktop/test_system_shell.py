from pathlib import Path

from redawnance.desktop.system_shell import explorer_select_command


def test_explorer_gets_the_path_quoted_on_its_own_so_spaces_still_select_the_file() -> None:
    path = Path("C:/Music/Night Drive Project/Samples/Recorded/take 1.wav")
    assert explorer_select_command(path) == f'explorer /select,"{path}"'
