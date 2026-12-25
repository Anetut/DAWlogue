import { TestBed } from "@angular/core/testing";

import type { PreferencesPayload } from "../../backend/app/models/preferences-payload";
import { SettingsDialog } from "./settings-dialog";

async function renderSettings(preferences: PreferencesPayload): Promise<{
  page: HTMLElement;
  changed: ReturnType<typeof vi.fn>;
}> {
  const fixture = TestBed.createComponent(SettingsDialog);
  fixture.componentRef.setInput("state", { changing: null, errorMessage: null });
  fixture.componentRef.setInput("preferences", preferences);
  fixture.componentRef.setInput("dawShortName", "Ableton");
  fixture.componentRef.setInput("appInfo", {
    name: "DAWlogue",
    version: "1.2.3",
    fileManagerName: "Explorer",
  });
  const changed = vi.fn();
  fixture.componentInstance.changed.subscribe(changed);
  await fixture.whenStable();
  return { page: fixture.nativeElement as HTMLElement, changed };
}

describe("SettingsDialog", () => {
  const preferences = {
    keepsEverySave: true,
    followsDaw: false,
    startsAtLogin: false,
    keepsRunningWhenClosed: true,
  };

  it("shows each preference as a switch in its group, with the version below", async () => {
    const { page } = await renderSettings(preferences);
    const groups = [...page.querySelectorAll(".group-title")].map((title) => title.textContent);
    expect(groups).toEqual(["Saves", "In the background"]);
    const switches = [...page.querySelectorAll<HTMLElement>(".switch")];
    expect(switches.map((button) => button.getAttribute("aria-checked"))).toEqual([
      "true",
      "false",
      "true",
      "false",
    ]);
    const labels = [...page.querySelectorAll(".row-label")].map((label) => label.textContent);
    expect(labels).toEqual([
      "Keep every save",
      "Follow the project open in Ableton",
      "Keep running when the window is closed",
      "Start when you log in",
    ]);
    expect(page.querySelector(".version")?.textContent).toBe("DAWlogue 1.2.3");
  });

  it("asks to turn a preference the other way when its switch is clicked", async () => {
    const { page, changed } = await renderSettings(preferences);
    page.querySelectorAll<HTMLElement>(".switch")[1]?.click();
    expect(changed).toHaveBeenCalledWith({ key: "followsDaw", isOn: true });
  });

  it("leaves out what the system doesn't offer, and the group when nothing is left", async () => {
    const withoutLogin = await renderSettings({ ...preferences, startsAtLogin: null });
    expect(withoutLogin.page.querySelectorAll(".switch")).toHaveLength(3);
    const linux = await renderSettings({
      ...preferences,
      startsAtLogin: null,
      keepsRunningWhenClosed: null,
    });
    expect(linux.page.querySelectorAll(".switch")).toHaveLength(2);
    expect(linux.page.textContent).not.toContain("In the background");
  });

  it("says closing still quits when DAWlogue starts at login but doesn't keep running", async () => {
    const { page } = await renderSettings({
      ...preferences,
      startsAtLogin: true,
      keepsRunningWhenClosed: false,
    });
    expect(page.querySelector(".group-note")?.textContent).toContain(
      "quits when you close its window",
    );
    const both = await renderSettings({ ...preferences, startsAtLogin: true });
    expect(both.page.querySelector(".group-note")).toBeNull();
  });
});
