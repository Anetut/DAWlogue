import { TestPayloads } from "../../testing/test-payloads";
import { TestBed } from "@angular/core/testing";

import type { SnapshotDialogState } from "./models/snapshot-dialog-state";
import { SnapshotDialog } from "./snapshot-dialog";

const OPEN_STATE: SnapshotDialogState = {
  suggestedLabel: "v1.1",
  head: { label: "v1.0", kind: "version" },
  comparedLabel: "v1.0",
  dawShortName: "Ableton",
  isModified: true,
  changeSummary: [
    TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM", "Added MIDI track 'Bass'"]),
  ],
  matchingVersion: null,
  updateBlockedReason: null,
  unusedAudioBytes: 0,
  isUpdate: false,
  isSaving: false,
  isChecking: false,
  errorMessage: null,
};

async function renderDialog(state: Partial<SnapshotDialogState> = {}) {
  const fixture = TestBed.createComponent(SnapshotDialog);
  fixture.componentRef.setInput("state", { ...OPEN_STATE, ...state });
  await fixture.whenStable();
  return { dialog: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("SnapshotDialog", () => {
  it("suggests the next version name", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector<HTMLInputElement>("input[type=text]")?.value).toBe("v1.1");
  });

  it("saves what was typed", async () => {
    const { dialog, page } = await renderDialog();
    const saved = vi.fn();
    dialog.save.subscribe(saved);
    const labelInput = page.querySelector<HTMLInputElement>("input[type=text]");
    const noteInput = page.querySelector<HTMLTextAreaElement>("textarea");
    if (!labelInput || !noteInput) throw new Error("dialog fields missing");
    labelInput.value = "v2.0";
    noteInput.value = "New arrangement";
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(saved).toHaveBeenCalledWith({ label: "v2.0", note: "New arrangement" });
  });

  it("lists what changed since the current version", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector("app-change-list .field__label")?.textContent.trim()).toBe(
      "Changes since v1.0",
    );
    const lines = [...page.querySelectorAll("app-change-list li")].map((item) => item.textContent);
    expect(lines).toEqual(["Tempo 120 → 124 BPM", "Added MIDI track 'Bass'"]);
  });

  it("points out an earlier version the project is back at", async () => {
    const { page } = await renderDialog({
      matchingVersion: { label: "v0.9", kind: "version", isExact: true },
    });
    expect(page.querySelector("app-matching-version-hint")?.textContent).toContain("Back to v0.9:");
  });

  it("shows no such hint for new work", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector("app-matching-version-hint")).toBeNull();
  });

  it("describes the project before the very first snapshot", async () => {
    const { page } = await renderDialog({
      head: null,
      comparedLabel: null,
      changeSummary: [
        TestPayloads.changeGroup("general", "", ["First snapshot: 2 tracks, 120 BPM, 5 files"]),
      ],
    });
    expect(page.querySelector("app-change-list .field__label")?.textContent.trim()).toBe(
      "What will be saved",
    );
  });

  it("says saving is under way, and why the very first snapshot takes long", async () => {
    const { page } = await renderDialog({
      head: null,
      isSaving: true,
    });
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Saving…");
    expect(page.querySelector(".busy-message")?.textContent).toContain(
      "The first version copies the whole project",
    );
  });

  it("adds no explanation when a later snapshot is saving", async () => {
    const { page } = await renderDialog({ isSaving: true });
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Saving…");
    expect(page.querySelector(".busy-message")).toBeNull();
  });

  it("offers to update the current version instead of saving a new one", async () => {
    const { dialog, page } = await renderDialog();
    const chosen = vi.fn();
    dialog.updateChange.subscribe(chosen);
    const update = page.querySelector<HTMLInputElement>(".update-version input");
    expect(page.querySelector(".update-version")?.textContent).toContain(
      "Update v1.0 with these changes",
    );
    update?.dispatchEvent(new Event("change"));
    expect(chosen).toHaveBeenCalledWith(true);
  });

  it("hides the name and note and names the version on the button when updating", async () => {
    const { page } = await renderDialog({ isUpdate: true });
    expect(page.querySelector<HTMLElement>(".new-version-fields")?.hidden).toBe(true);
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Update v1.0");
  });

  it("says why the current version can't be updated", async () => {
    const reason = "Versions were saved after v1.0, so it can't change: save a new version.";
    const { page } = await renderDialog({ updateBlockedReason: reason });
    expect(page.querySelector<HTMLInputElement>(".update-version input")?.disabled).toBe(true);
    expect(page.querySelector(".update-version .choice-detail")?.textContent.trim()).toBe(reason);
  });

  it("mentions unused audio once it is a lot, and not before", async () => {
    const { page } = await renderDialog({ unusedAudioBytes: 177 * 1024 * 1024 });
    expect(page.querySelector(".unused-audio-hint")?.textContent).toBe(
      "177 MB of audio in the project folder is not used by any set. Review it from Project › Unused audio…",
    );
    const quiet = await renderDialog({ unusedAudioBytes: 4 * 1024 * 1024 });
    expect(quiet.page.querySelector(".unused-audio-hint")).toBeNull();
  });

  it("offers no update for the very first snapshot", async () => {
    const { page } = await renderDialog({ head: null });
    expect(page.querySelector(".save-as")).toBeNull();
  });

  it("warns when nothing changed since the current version", async () => {
    const { page } = await renderDialog({
      isModified: false,
      changeSummary: [TestPayloads.changeGroup("general", "", ["No file changes"])],
    });
    expect(page.querySelector("app-change-list")).toBeNull();
    expect(page.querySelector(".warning")?.textContent.trim()).toBe(
      "Nothing changed on disk since v1.0. If you changed something in Ableton, save it there, " +
        "then check again. Or save the project, unchanged, as a new version under another name.",
    );
    const buttons = [...page.querySelectorAll(".actions button")].map((b) => b.textContent.trim());
    expect(buttons).toEqual(["Check again", "Cancel", "Save anyway"]);
  });

  it("asks to check again, and says so while it does", async () => {
    const { dialog, page } = await renderDialog({ isModified: false });
    const checked = vi.fn();
    dialog.checkAgain.subscribe(checked);
    page.querySelector<HTMLElement>(".secondary")?.click();
    expect(checked).toHaveBeenCalledOnce();
    const checking = await renderDialog({ isModified: false, isChecking: true });
    expect(checking.page.querySelector("button[type=submit]")?.textContent.trim()).toBe(
      "Checking…",
    );
  });

  it("offers no check again, and saves as usual, when something changed", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".secondary")).toBeNull();
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Save version");
  });
});
