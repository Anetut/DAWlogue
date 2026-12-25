import { TestBed } from "@angular/core/testing";

import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { NameSaveDialogService } from "./name-save-dialog.service";

describe("NameSaveDialogService", () => {
  const backend = { suggestSaveLabel: vi.fn(), nameSave: vi.fn() };
  let store: ProjectStore;
  let dialog: NameSaveDialogService;

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.suggestSaveLabel.mockResolvedValue("v1.0.1");
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.projectWithSaves()); // v1.1 (head) · 3 saves · v1.0
    dialog = TestBed.inject(NameSaveDialogService);
  });

  it("names the save with the suggested name, selects it and says so", async () => {
    const project = TestPayloads.projectWithSaves();
    const named = project.snapshots.map((snapshot) =>
      snapshot.id === "save2"
        ? { ...snapshot, kind: "version" as const, label: "v1.0.1" }
        : snapshot,
    );
    backend.nameSave.mockResolvedValue({ ...project, snapshots: named });
    await dialog.open("save2");
    expect(dialog.state()?.suggestedLabel).toBe("v1.0.1");
    await dialog.name("v1.0.1", "the groove");
    expect(backend.nameSave).toHaveBeenCalledWith("save2", "v1.0.1", "the groove");
    expect(store.selectedSnapshotId()).toBe("save2");
    expect(dialog.state()).toBeNull();
    expect(shownToasts()).toEqual(["The save is now v1.0.1"]);
  });

  it("opens only for a save", async () => {
    await dialog.open("v10");
    expect(dialog.state()).toBeNull();
    expect(backend.suggestSaveLabel).not.toHaveBeenCalled();
  });

  it("keeps the dialog open with Python's message when the name is refused", async () => {
    backend.nameSave.mockRejectedValue(new Error("A version named 'v1.1' already exists."));
    await dialog.open("save2");
    await dialog.name("v1.1", "");
    expect(dialog.state()?.errorMessage).toBe("A version named 'v1.1' already exists.");
    expect(dialog.state()?.isSaving).toBe(false);
  });
});
