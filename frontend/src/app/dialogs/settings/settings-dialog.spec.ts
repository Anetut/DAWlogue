import { ApplicationRef } from "@angular/core";
import { TestBed } from "@angular/core/testing";

import type { PreferencesPayload } from "../../backend/app/models/preferences-payload";
import type { ExportFolderPayload } from "../../backend/history/models/export-folder-payload";
import { TestPayloads } from "../../testing/test-payloads";
import { SettingsDialog } from "./settings-dialog";

async function renderSettings(
  preferences: PreferencesPayload,
  exportFolder: ExportFolderPayload | null = null,
): Promise<{
  page: HTMLElement;
  changed: ReturnType<typeof vi.fn>;
  dialog: SettingsDialog;
}> {
  const fixture = TestBed.createComponent(SettingsDialog);
  fixture.componentRef.setInput("state", { changing: null, errorMessage: null, exportFolder });
  fixture.componentRef.setInput("preferences", preferences);
  fixture.componentRef.setInput("dawShortName", "Ableton");
  const changed = vi.fn();
  fixture.componentInstance.changed.subscribe(changed);
  await fixture.whenStable();
  return {
    page: fixture.nativeElement as HTMLElement,
    changed,
    dialog: fixture.componentInstance,
  };
}

describe("SettingsDialog", () => {
  const preferences = TestPayloads.preferences({ followsDaw: false });

  it("shows each preference as a switch in its group", async () => {
    const { page } = await renderSettings(preferences);
    const groups = [...page.querySelectorAll(".group-title")].map((title) => title.textContent);
    expect(groups).toEqual(["Saves", "Exports", "Unsaved changes in Ableton", "In the background"]);
    const switches = [...page.querySelectorAll<HTMLElement>(".switch")];
    expect(switches.map((button) => button.getAttribute("aria-checked"))).toEqual([
      "true",
      "false",
      "true",
      "true",
      "false",
      "true",
      "false",
    ]);
    const labels = [...page.querySelectorAll(".row-label")].map((label) =>
      label.textContent.trim(),
    );
    expect(labels).toEqual([
      "Keep every save",
      "Follow the project open in Ableton",
      "Attach mixes you export to their version",
      "Export folder",
      "Remind me",
      "Save for me when I pause Experimental",
      "After",
      "Keep running when the window is closed",
      "Start when you log in",
    ]);
    expect(page.querySelector(".version")).toBeNull(); // the version is in the Help menu
  });

  it("asks to turn a preference the other way when its switch is clicked", async () => {
    const { page, changed } = await renderSettings(preferences);
    page.querySelectorAll<HTMLElement>(".switch")[1]?.click();
    expect(changed).toHaveBeenCalledWith({ followsDaw: true });
  });

  it("offers reminders and saving as two switches, saving marked experimental", async () => {
    const { page, changed } = await renderSettings(preferences);
    const rows = [...page.querySelectorAll<HTMLElement>(".row")];
    const saveRow = rows.find((row) => row.textContent.includes("Save for me when I pause"));
    expect(saveRow?.querySelector(".row-tag")?.textContent.trim()).toBe("Experimental");
    saveRow?.querySelector<HTMLElement>(".switch")?.click();
    expect(changed).toHaveBeenCalledWith({ savesUnsavedChanges: true });
  });

  it("says reminders come only when it can't save, once saving is on too", async () => {
    const remindOnly = await renderSettings(preferences);
    expect(remindOnly.page.textContent).toContain("keeps unsaved changes only in memory");
    const both = await renderSettings({ ...preferences, savesUnsavedChanges: true });
    expect(both.page.textContent).toContain("Only when ReDAWnance can't save for you");
  });

  it("shows the minutes on the fader and in the field", async () => {
    const { page } = await renderSettings(preferences);
    const fader = page.querySelector<HTMLInputElement>(".fader");
    const field = page.querySelector<HTMLInputElement>(".minutes-field input");
    expect([fader?.min, fader?.max, fader?.value]).toEqual(["1", "60", "15"]);
    expect(field?.value).toBe("15");
  });

  it("follows the fader in the field while it moves, and keeps the minutes once let go", async () => {
    const { page, changed } = await renderSettings(preferences);
    const fader = page.querySelector<HTMLInputElement>(".fader");
    if (!fader) throw new Error("no fader");
    fader.value = "7";
    fader.dispatchEvent(new Event("input"));
    await TestBed.inject(ApplicationRef).whenStable();
    expect(page.querySelector<HTMLInputElement>(".minutes-field input")?.value).toBe("7");
    expect(changed).not.toHaveBeenCalled();
    fader.dispatchEvent(new Event("change"));
    expect(changed).toHaveBeenCalledWith({ unsavedChangesMinutes: 7 });
  });

  it.each([
    ["a number in range", "42", 42, "42"],
    ["more than an hour", "75", 60, "60"],
    ["less than a minute", "0", 1, "1"],
    ["part of a minute", "7.4", 7, "7"],
  ])("keeps typed minutes: %s", async (_case, typed, kept, shown) => {
    const { page, changed } = await renderSettings(preferences);
    const field = page.querySelector<HTMLInputElement>(".minutes-field input");
    if (!field) throw new Error("no field");
    field.value = typed;
    field.dispatchEvent(new Event("change")); // Enter, or leaving the field
    expect(changed).toHaveBeenCalledWith({ unsavedChangesMinutes: kept });
    expect(field.value).toBe(shown);
  });

  it("puts an emptied field back to the kept minutes, asking nothing", async () => {
    const { page, changed } = await renderSettings(preferences);
    const field = page.querySelector<HTMLInputElement>(".minutes-field input");
    if (!field) throw new Error("no field");
    field.value = "";
    field.dispatchEvent(new Event("change"));
    expect(changed).not.toHaveBeenCalled();
    expect(field.value).toBe("15");
  });

  it("asks no 'after how long' when neither reminders nor saving are on", async () => {
    const { page } = await renderSettings({ ...preferences, remindsOfUnsavedChanges: false });
    expect(page.querySelector(".fader")).toBeNull();
  });

  it("leaves out what the system doesn't offer, and the group when nothing is left", async () => {
    const withoutLogin = await renderSettings({ ...preferences, startsAtLogin: null });
    expect(withoutLogin.page.querySelectorAll(".switch")).toHaveLength(6);
    const linux = await renderSettings({
      ...preferences,
      startsAtLogin: null,
      keepsRunningWhenClosed: null,
      remindsOfUnsavedChanges: null,
      savesUnsavedChanges: null,
    });
    expect(linux.page.querySelectorAll(".switch")).toHaveLength(3); // saves, follow, exports
    expect(linux.page.textContent).not.toContain("In the background");
    expect(linux.page.textContent).not.toContain("Unsaved changes");
  });

  function folderRow(page: HTMLElement): { description: string; button: string | null } {
    const row = page.querySelector(".row--link");
    return {
      description: row?.querySelector(".row-description")?.textContent.trim() ?? "",
      button: row?.querySelector("button")?.textContent.trim() ?? null,
    };
  }

  it("shows where mixes go without a project, with nowhere to change it from here", async () => {
    const { page } = await renderSettings(preferences);
    expect(folderRow(page)).toEqual({ description: "Exports, in each project", button: null });
  });

  it("shows the open project's export folder, and the default when it has its own", async () => {
    const own: ExportFolderPayload = {
      folder: "D:/Bounces",
      isInProject: false,
      isProjectsOwn: true,
      defaultFolder: "Exports",
      defaultIsInProject: true,
    };
    const { page, dialog } = await renderSettings(preferences, own);
    expect(folderRow(page)).toEqual({
      description: "D:/Bounces, for this project. Other projects: Exports, in each project.",
      button: "Change…",
    });
    const asked = vi.fn();
    dialog.exportFolderAsked.subscribe(asked);
    page.querySelector<HTMLButtonElement>(".row--link button")?.click();
    expect(asked).toHaveBeenCalledOnce();
  });

  it("says closing still quits when ReDAWnance starts at login but doesn't keep running", async () => {
    const { page } = await renderSettings({
      ...preferences,
      startsAtLogin: true,
      keepsRunningWhenClosed: false,
    });
    const notes = [...page.querySelectorAll(".group-note")].map((note) => note.textContent);
    expect(notes.at(-1)).toContain("quits when you close its window");
    const both = await renderSettings({ ...preferences, startsAtLogin: true });
    expect(both.page.textContent).not.toContain("quits when you close its window");
  });
});
