import { TestBed } from "@angular/core/testing";

import { ProjectStore } from "../../project/project.store";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { ExportFolderDialogService } from "../export-folder/export-folder-dialog.service";
import { SettingsDialogService } from "./settings-dialog.service";

describe("SettingsDialogService", () => {
  const backend = {
    updatePreferences: vi.fn(),
    getExportFolder: vi.fn(),
    getPreferences: vi.fn(),
  };
  let store: ProjectStore;
  let dialog: SettingsDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(SettingsDialogService);
  });

  it("changes one preference at once and shows what Python kept", async () => {
    backend.updatePreferences.mockResolvedValue(
      TestPayloads.preferences({ keepsEverySave: false }),
    );
    dialog.open();
    await dialog.change({ keepsEverySave: false });
    expect(backend.updatePreferences).toHaveBeenCalledWith({ keepsEverySave: false });
    expect(store.keepsEverySave()).toBe(false);
    expect(dialog.state()).toEqual({ changing: null, errorMessage: null, exportFolder: null });
  });

  it("shows the open project's export folder, and swaps Settings for its panel", async () => {
    const folder = {
      folder: "Exports",
      isInProject: true,
      isProjectsOwn: false,
      defaultFolder: "Exports",
      defaultIsInProject: true,
    };
    backend.getExportFolder.mockResolvedValue(folder);
    store.setProject(TestPayloads.project());
    dialog.open();
    await vi.waitFor(() => {
      expect(dialog.state()?.exportFolder).toEqual(folder);
    });
    await dialog.openExportFolder();
    expect(dialog.state()).toBeNull();
    expect(TestBed.inject(ExportFolderDialogService).state()?.folder).toEqual(folder);
  });

  it("says in the window when a change fails, and keeps what was there", async () => {
    backend.updatePreferences.mockRejectedValue(new Error("Could not change it"));
    dialog.open();
    await dialog.change({ startsAtLogin: true });
    expect(dialog.state()?.errorMessage).toBe("Could not change it");
    expect(store.preferences().startsAtLogin).toBeNull();
  });

  it("changes a choice the same way", async () => {
    backend.updatePreferences.mockResolvedValue(
      TestPayloads.preferences({ unsavedChangesMinutes: 30 }),
    );
    dialog.open();
    await dialog.change({ unsavedChangesMinutes: 30 });
    expect(backend.updatePreferences).toHaveBeenCalledWith({ unsavedChangesMinutes: 30 });
    expect(store.preferences().unsavedChangesMinutes).toBe(30);
  });

  it("sends a change asked for meanwhile right after, only the newest", async () => {
    let finishFirst: (value: unknown) => void = () => undefined;
    backend.updatePreferences
      .mockReturnValueOnce(new Promise((resolve) => (finishFirst = resolve)))
      .mockResolvedValue(TestPayloads.preferences({ unsavedChangesMinutes: 9 }));
    dialog.open();
    const first = dialog.change({ unsavedChangesMinutes: 7 });
    await dialog.change({ unsavedChangesMinutes: 8 });
    await dialog.change({ unsavedChangesMinutes: 9 });
    finishFirst(TestPayloads.preferences({ unsavedChangesMinutes: 7 }));
    await first;
    expect(backend.updatePreferences.mock.calls).toEqual([
      [{ unsavedChangesMinutes: 7 }],
      [{ unsavedChangesMinutes: 9 }],
    ]);
    expect(store.preferences().unsavedChangesMinutes).toBe(9);
  });

  it("closes with Done", () => {
    dialog.open();
    dialog.close();
    expect(dialog.state()).toBeNull();
  });
});
