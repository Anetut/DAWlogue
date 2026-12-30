from redawnance.desktop.background_running import BackgroundRunning
from redawnance.desktop.tray import Tray, TrayItem


class FakeTray:
    def __init__(self, shows: bool = True, notifies: bool = True) -> None:
        self.items: list[TrayItem] = []
        self.notices: list[tuple[str, str]] = []
        self._shows = shows
        self._notifies = notifies
        self.is_showing = False
        self.is_stopped = False

    def start(self) -> bool:
        self.is_showing = self._shows
        return self.is_showing

    def notify(self, title: str, message: str) -> bool:
        self.notices.append((title, message))
        return self._notifies

    def stop(self) -> None:
        self.is_stopped = True


class FakeWindow:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def show(self) -> None:
        self.calls.append("show")

    def restore(self) -> None:
        self.calls.append("restore")

    def hide(self) -> None:
        self.calls.append("hide")

    def destroy(self) -> None:
        self.calls.append("destroy")


class Notice:
    def __init__(self) -> None:
        self.is_shown = False

    def remember(self) -> None:
        self.is_shown = True


def start(
    tray: FakeTray | None, keeps_running: bool = True
) -> tuple[BackgroundRunning, FakeWindow, Notice, bool]:
    notice = Notice()

    def factory(items: list[TrayItem]) -> Tray | None:
        if tray is not None:
            tray.items = items
        return tray

    background = BackgroundRunning(
        lambda: notice.is_shown, notice.remember, lambda: keeps_running, factory
    )
    is_in_tray = background.start_tray()
    window = FakeWindow()
    background.attach_window(window)
    return background, window, notice, is_in_tray


def test_closing_the_window_hides_it_in_the_tray_and_says_so_once() -> None:
    tray = FakeTray()
    background, window, notice, is_in_tray = start(tray)
    assert is_in_tray
    assert background.stays_open_on_close() is False
    assert background.stays_open_on_close() is False
    assert window.calls == ["hide", "hide"]
    assert [title for title, _ in tray.notices] == ["ReDAWnance is still running"]
    assert notice.is_shown


def test_the_notice_counts_only_once_the_system_showed_it() -> None:
    tray = FakeTray(notifies=False)  # the macOS menu bar has no notifications
    background, _, notice, _ = start(tray)
    background.stays_open_on_close()
    assert not notice.is_shown


def test_the_tray_menu_opens_the_window_or_quits() -> None:
    tray = FakeTray()
    background, window, _, _ = start(tray)
    assert [item.label for item in tray.items] == ["Open ReDAWnance", "Quit ReDAWnance"]
    tray.items[0].action()
    tray.items[1].action()
    assert window.calls == ["show", "restore", "destroy"]
    assert background.stays_open_on_close() is True  # quitting: the window really closes
    background.stop()
    assert tray.is_stopped


def test_without_a_tray_closing_quits() -> None:
    background, window, _, is_in_tray = start(None)
    assert not is_in_tray
    assert background.stays_open_on_close() is True
    assert window.calls == []


def test_a_tray_that_could_not_show_does_not_keep_the_window() -> None:
    background, _, _, is_in_tray = start(FakeTray(shows=False))
    assert not is_in_tray
    assert background.stays_open_on_close() is True


def test_closing_quits_when_the_user_turned_keeping_running_off() -> None:
    background, window, _, is_in_tray = start(FakeTray(), keeps_running=False)
    assert is_in_tray  # the tray still shows, with Open and Quit
    assert background.is_available
    assert background.stays_open_on_close() is True
    assert window.calls == []


def test_notifications_for_others_come_from_the_tray_icon_while_it_shows() -> None:
    tray = FakeTray()
    background = BackgroundRunning(lambda: False, lambda: None, tray_factory=lambda _: tray)
    assert not background.notify("Unsaved changes", "Save with Ctrl+S.")  # not started yet
    background.start_tray()
    assert background.notify("Unsaved changes", "Save with Ctrl+S.")
    assert tray.notices == [("Unsaved changes", "Save with Ctrl+S.")]


def test_without_a_tray_there_are_no_notifications() -> None:
    background = BackgroundRunning(lambda: False, lambda: None, tray_factory=lambda _: None)
    background.start_tray()
    assert not background.notify("Unsaved changes", "Save with Ctrl+S.")
