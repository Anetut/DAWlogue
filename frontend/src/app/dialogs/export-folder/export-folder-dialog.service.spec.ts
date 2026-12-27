import { TestBed } from "@angular/core/testing";

import type { ExportFolderPayload } from "../../backend/history/models/export-folder-payload";
import { ProjectStore } from "../../project/project.store";
import { TestBackends } from "../../testing/test-backends";
import { TestPayloads } from "../../testing/test-payloads";
import { ExportFolderDialogService } from "./export-folder-dialog.service";

describe("ExportFolderDialogService", () => {
  const byDefault: ExportFolderPayload = {
    folder: "Exports",
    isInProject: true,
    isProjectsOwn: false,
    defaultFolder: "Exports",
    defaultIsInProject: true,
  };
  const own: ExportFolderPayload = { ...byDefault, folder: "Mixes/Final", isProjectsOwn: true };
  const backend = {
    getExportFolder: vi.fn(),
    chooseExportFolder: vi.fn(),
    useDefaultExportFolder: vi.fn(),
    getPreferences: vi.fn(),
  };
  let dialog: ExportFolderDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getExportFolder.mockResolvedValue(byDefault);
    backend.chooseExportFolder.mockResolvedValue(own);
    backend.useDefaultExportFolder.mockResolvedValue(byDefault);
    backend.getPreferences.mockResolvedValue(TestPayloads.preferences());
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    TestBed.inject(ProjectStore).setProject(TestPayloads.project());
    dialog = TestBed.inject(ExportFolderDialogService);
  });

  it("shows where the open project's mixes go", async () => {
    await dialog.open();
    expect(dialog.state()?.projectName).toBe("Song Project");
    expect(dialog.state()?.folder).toEqual(byDefault);
  });

  it("picks the project's own folder, or the default for the others too when ticked", async () => {
    await dialog.open();
    await dialog.choose();
    expect(backend.chooseExportFolder).toHaveBeenCalledWith(false);
    expect(dialog.state()?.folder).toEqual(own);
    dialog.toggleForOtherProjects();
    await dialog.choose();
    expect(backend.chooseExportFolder).toHaveBeenLastCalledWith(true);
    expect(backend.getPreferences).toHaveBeenCalled(); // the default Settings names, again
    expect(dialog.state()?.isForOtherProjectsToo).toBe(false); // done: unticked again
  });

  it("keeps everything as it was when the folder picker is cancelled", async () => {
    backend.chooseExportFolder.mockResolvedValue(null);
    await dialog.open();
    await dialog.choose();
    expect(dialog.state()?.folder).toEqual(byDefault);
    expect(dialog.state()?.isBusy).toBe(false);
  });

  it("says in the panel why a folder can't be the export folder", async () => {
    backend.chooseExportFolder.mockRejectedValue(new Error("'Samples' can't be the export folder"));
    await dialog.open();
    await dialog.choose();
    expect(dialog.state()?.errorMessage).toBe("'Samples' can't be the export folder");
  });

  it("goes back to the default", async () => {
    backend.getExportFolder.mockResolvedValue(own);
    await dialog.open();
    await dialog.useDefault();
    expect(dialog.state()?.folder.isProjectsOwn).toBe(false);
  });
});
