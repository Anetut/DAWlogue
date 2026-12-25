import { TestBed } from "@angular/core/testing";

import { TestBackends } from "../../testing/test-backends";
import { ProjectStore } from "../../project/project.store";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { ToastService } from "../../shared/toasts/toast.service";
import { TestPayloads } from "../../testing/test-payloads";
import { RenameBranchDialogService } from "./rename-branch-dialog.service";

describe("RenameBranchDialogService", () => {
  const backend = { renameBranch: vi.fn() };
  let store: ProjectStore;
  let dialog: RenameBranchDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    dialog = TestBed.inject(RenameBranchDialogService);
    store.setProject(TestPayloads.branchedProject());
  });

  it("opens with the branch's current name", () => {
    const branch = TestPayloads.branchedProject().branches[1];
    if (!branch) throw new Error("the test project has two branches");
    dialog.open(branch.id);
    expect(dialog.state()).toEqual({
      branchId: branch.id,
      currentName: branch.name,
      isSaving: false,
      errorMessage: null,
    });
  });

  it("renames, updates the project and closes", async () => {
    const project = TestPayloads.branchedProject();
    const branch = project.branches[1];
    if (!branch) throw new Error("the test project has two branches");
    const renamed = {
      ...project,
      branches: project.branches.map((candidate) =>
        candidate.id === branch.id ? { ...candidate, name: "half time" } : candidate,
      ),
    };
    backend.renameBranch.mockResolvedValue(renamed);
    dialog.open(branch.id);
    await dialog.rename("half time");
    expect(backend.renameBranch).toHaveBeenCalledWith(branch.id, "half time");
    expect(store.project()?.branches.map((candidate) => candidate.name)).toContain("half time");
    expect(dialog.state()).toBeNull();
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toBe("Branch renamed to half time");
  });

  it("keeps the dialog open with Python's message when renaming fails", async () => {
    backend.renameBranch.mockRejectedValue(new Error("Snapshot x does not exist."));
    dialog.open("main");
    await dialog.rename("x");
    expect(dialog.state()?.errorMessage).toBe("Snapshot x does not exist.");
    expect(TestBed.inject(TaskQueue).isBusy()).toBe(false);
  });
});
