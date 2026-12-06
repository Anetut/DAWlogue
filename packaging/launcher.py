"""What the packaged app runs. PyInstaller needs a script file; `python -m dawlogue` is not one."""

from dawlogue.__main__ import main

main()
