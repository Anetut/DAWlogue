import { TestBed } from "@angular/core/testing";

import { TestBackendMocks } from "../testing/test-backend-mocks";
import { TestBackends } from "../testing/test-backends";
import { TestPayloads } from "../testing/test-payloads";
import { TaskQueue } from "../shared/task-queue/task-queue";
import { ToastService } from "../shared/toasts/toast.service";
import { VersionActions } from "./version-actions";
import { ProjectStore } from "./project.store";

describe("VersionActions", () => {
  let backend: ReturnType<typeof TestBackendMocks.projectActions>;
  let store: ProjectStore;
  let actions: VersionActions;

  beforeEach(() => {
    backend = TestBackendMocks.projectActions();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    actions = TestBed.inject(VersionActions);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  it("makes a branch the main line and says how to undo it", async () => {
    const project = TestPayloads.branchedProject();
    store.setProject(project);
    backend.makeMainBranch.mockResolvedValue(project);
    await actions.makeMainBranch("s3");
    expect(backend.makeMainBranch).toHaveBeenCalledWith("s3");
    expect(shownToasts()).toEqual([
      '"branch from v1.0" is now the main line. To undo, make the other line main.',
    ]);
  });

  it("undoes a version's update and says the project folder stayed", async () => {
    const project = TestPayloads.branchedProject();
    store.setProject(project);
    backend.undoVersionUpdate.mockResolvedValue(project);
    await actions.undoVersionUpdate("s3");
    expect(backend.undoVersionUpdate).toHaveBeenCalledWith("s3");
    expect(shownToasts()).toEqual([
      "v1.0.1 is back to how it was before the update. Your project folder didn't change.",
    ]);
  });

  describe("saveNote", () => {
    it("saves the note and shows the updated version", async () => {
      store.setProject(TestPayloads.project());
      const updated = TestPayloads.project({
        snapshots: [TestPayloads.snapshot({ note: "bridge" })],
      });
      backend.updateNote.mockResolvedValue(updated);
      await actions.saveNote({ snapshotId: "s1", note: "bridge" });
      expect(backend.updateNote).toHaveBeenCalledWith("s1", "bridge");
      expect(store.selectedSnapshot()?.note).toBe("bridge");
      expect(shownToasts()).toEqual(["Note saved"]);
    });

    it("reports a failed save", async () => {
      backend.updateNote.mockRejectedValue(new Error("Snapshot s9 does not exist."));
      await actions.saveNote({ snapshotId: "s9", note: "x" });
      expect(shownToasts()).toEqual(["Snapshot s9 does not exist."]);
      expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
    });
  });
});
