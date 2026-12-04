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
