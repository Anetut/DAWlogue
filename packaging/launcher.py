"""What the packaged app runs. PyInstaller needs a script file; `python -m redawnance` is
not one."""

from redawnance.__main__ import main

main()
