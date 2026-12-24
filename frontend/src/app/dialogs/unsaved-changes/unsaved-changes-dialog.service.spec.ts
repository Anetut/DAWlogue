import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import { ProjectStore } from "../../project/project.store";
import { ToastService } from "../../shared/toasts/toast.service";
import { SnapshotDialogService } from "../snapshot/snapshot-dialog.service";
import { TestPayloads } from "../../testing/test-payloads";
import { UnsavedChangesDialogService } from "./unsaved-changes-dialog.service";

describe("UnsavedChangesDialogService", () => {
  const backend = {
    getUnsavedChanges: vi.fn(),
    getWorkingStatus: vi.fn(),
    prepareSnapshot: vi.fn(),
  };
  let dialog: UnsavedChangesDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    TestBed.inject(ProjectStore).setProject(TestPayloads.project());
    dialog = TestBed.inject(UnsavedChangesDialogService);
  });

  it("shows what changed since the current version", async () => {
    const matchingVersion = { label: "v0.9", kind: "version", isExact: true };
    backend.getUnsavedChanges.mockResolvedValue({
      isModified: true,
      changeSummary: [TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"])],
      matchingVersion,
    });
    await dialog.open();
    expect(dialog.state()).toEqual({
      headLabel: "v1.0",
      changeSummary: [TestPayloads.changeGroup("general", "", ["Tempo 120 → 124 BPM"])],
      matchingVersion,
    });
  });

  it("says so instead of opening when nothing changed after all", async () => {
    backend.getUnsavedChanges.mockResolvedValue({
      isModified: false,
      changeSummary: [],
      matchingVersion: null,
    });
    backend.getWorkingStatus.mockResolvedValue(TestPayloads.status());
    await dialog.open();
    expect(dialog.state()).toBeNull();
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toBe(
      "Nothing changed on disk since v1.0.",
    );
    expect(backend.getWorkingStatus).toHaveBeenCalled();
  });

  it("hands over to the save dialog", async () => {
    backend.getUnsavedChanges.mockResolvedValue({
      isModified: true,
      changeSummary: [TestPayloads.changeGroup("general", "", ["x"])],
      matchingVersion: null,
    });
    backend.prepareSnapshot.mockResolvedValue({
      suggestedLabel: "v1.1",
      isModified: true,
      changeSummary: [TestPayloads.changeGroup("general", "", ["x"])],
    });
    await dialog.open();
    await dialog.saveSnapshot();
    expect(dialog.state()).toBeNull();
    expect(TestBed.inject(SnapshotDialogService).state()?.suggestedLabel).toBe("v1.1");
  });
});
