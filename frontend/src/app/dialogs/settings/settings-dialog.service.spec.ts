import { TestBed } from "@angular/core/testing";

import { ProjectStore } from "../../project/project.store";
import { TestBackends } from "../../testing/test-backends";
import { SettingsDialogService } from "./settings-dialog.service";

describe("SettingsDialogService", () => {
  const backend = { updatePreferences: vi.fn() };
  let store: ProjectStore;
  let dialog: SettingsDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(SettingsDialogService);
  });

  it("changes one preference at once and shows what Python kept", async () => {
    backend.updatePreferences.mockResolvedValue({
      keepsEverySave: false,
      followsDaw: true,
      startsAtLogin: null,
      keepsRunningWhenClosed: null,
    });
    dialog.open();
    await dialog.change("keepsEverySave", false);
    expect(backend.updatePreferences).toHaveBeenCalledWith({ keepsEverySave: false });
    expect(store.keepsEverySave()).toBe(false);
    expect(dialog.state()).toEqual({ changing: null, errorMessage: null });
  });

  it("says in the window when a change fails, and keeps what was there", async () => {
    backend.updatePreferences.mockRejectedValue(new Error("Could not change it"));
    dialog.open();
    await dialog.change("startsAtLogin", true);
    expect(dialog.state()?.errorMessage).toBe("Could not change it");
    expect(store.preferences().startsAtLogin).toBeNull();
  });

  it("closes with Done", () => {
    dialog.open();
    dialog.close();
    expect(dialog.state()).toBeNull();
  });
});
