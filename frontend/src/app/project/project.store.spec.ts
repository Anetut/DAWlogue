import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../testing/test-payloads";
import { ProjectStore } from "./project.store";

describe("ProjectStore", () => {
  let store: ProjectStore;

  beforeEach(() => {
    store = TestBed.inject(ProjectStore);
  });

  describe("setProject", () => {
    it("selects the version you are on when nothing is selected yet", () => {
      store.setProject(TestPayloads.branchedProject());
      expect(store.selectedSnapshot()?.label).toBe("v1.0.1");
    });

    it("keeps the selection when that version still exists", () => {
      store.setProject(TestPayloads.branchedProject(), "s2");
      store.setProject(TestPayloads.branchedProject());
      expect(store.selectedSnapshotId()).toBe("s2");
    });

    it("falls back to the newest version when there is no head", () => {
      const project = TestPayloads.branchedProject();
      store.setProject({ ...project, status: TestPayloads.status({ headSnapshotId: null }) });
      expect(store.selectedSnapshotId()).toBe("s3");
    });
  });

  it("knows which version you are on", () => {
    store.setProject(TestPayloads.branchedProject());
    expect(store.headSnapshot()?.label).toBe("v1.0.1");
  });

  describe("statusProblem", () => {
    const reason =
      "ReDAWnance can't read the folder 'Samples/Locked' in this project (Access is denied).";

    it("waits for a second failed check in a row: one can be a hiccup", () => {
      store.setProject(TestPayloads.project());
      store.noteFailedStatusCheck(reason);
      expect(store.statusProblem()).toBeNull();
      store.noteFailedStatusCheck(reason);
      expect(store.statusProblem()).toBe(reason);
    });

    it("knows when the problem is that the project folder is gone, until it clears", () => {
      store.setProject(TestPayloads.project());
      store.noteFailedStatusCheck(reason, "ProjectFolderGoneError");
      expect(store.isProjectFolderGone()).toBe(false); // nothing shown yet
      store.noteFailedStatusCheck(reason, "ProjectFolderGoneError");
      expect([store.isProjectFolderGone(), store.isHistoryUnreachable()]).toEqual([true, true]);
      store.setWorkingStatus(TestPayloads.status());
      expect([store.isProjectFolderGone(), store.isHistoryUnreachable()]).toEqual([false, false]);
    });

    it("knows that only the history is gone: the folder is there, saving is not", () => {
      store.setProject(TestPayloads.project());
      store.noteFailedStatusCheck(reason, "HistoryFolderGoneError");
      store.noteFailedStatusCheck(reason, "HistoryFolderGoneError");
      expect([store.isProjectFolderGone(), store.isHistoryUnreachable()]).toEqual([false, true]);
    });

    it("clears with the next status from Python, and counts from the start again", () => {
      store.setProject(TestPayloads.project());
      store.noteFailedStatusCheck(reason);
      store.noteFailedStatusCheck(reason);
      store.setWorkingStatus(TestPayloads.status());
      expect(store.statusProblem()).toBeNull();
      store.noteFailedStatusCheck(reason);
      expect(store.statusProblem()).toBeNull();
    });

    it("clears when the project is loaded again or closed", () => {
      store.setProject(TestPayloads.project());
      store.noteFailedStatusCheck(reason);
      store.noteFailedStatusCheck(reason);
      store.setProject(TestPayloads.project());
      expect(store.statusProblem()).toBeNull();
      store.noteFailedStatusCheck(reason);
      store.noteFailedStatusCheck(reason);
      store.clearProject();
      expect(store.statusProblem()).toBeNull();
    });
  });

  describe("setWorkingStatus", () => {
    it("keeps the same project object when the status did not change", () => {
      store.setProject(TestPayloads.project());
      const before = store.project();
      store.setWorkingStatus(TestPayloads.status());
      expect(store.project()).toBe(before);
    });

    it("updates the status when it changed", () => {
      store.setProject(TestPayloads.project());
      store.setWorkingStatus(TestPayloads.status({ isModified: true, changedFileCount: 1 }));
      expect(store.project()?.status.isModified).toBe(true);
    });
  });
});
