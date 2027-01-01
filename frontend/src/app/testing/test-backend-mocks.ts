/**
 * Fake backends for specs: every call a mock the test controls (Python is not running in
 * tests). Pass one to TestBackends.provide().
 */
export class TestBackendMocks {
  /** Every backend call the project's actions make (ProjectOpening, ProjectActions,
   * VersionActions, PreviewActions). */
  static projectActions() {
    return {
      getAppInfo: vi.fn(),
      getLayout: vi.fn().mockResolvedValue({ isDetailsPanelCollapsed: false }),
      getPreferences: vi.fn().mockResolvedValue({ keepsEverySave: true }),
      getNewProject: vi.fn().mockResolvedValue(null),
      setDetailsPanelCollapsed: vi.fn().mockResolvedValue(undefined),
      closeProject: vi.fn(),
      reopenLastProject: vi.fn(),
      chooseProjectFolder: vi.fn(),
      openProject: vi.fn(),
      getRecentProjects: vi.fn(),
      openRecentProject: vi.fn(),
      removeRecentProject: vi.fn(),
      getProject: vi.fn(),
      getWorkingStatus: vi.fn(),
      updateNote: vi.fn(),
      choosePreview: vi.fn(),
      downloadPreview: vi.fn(),
      openWorkingSet: vi.fn(),
      openLogFolder: vi.fn(),
      showProjectFolder: vi.fn(),
      removePreview: vi.fn(),
      relinkProject: vi.fn(),
      relocateRecentProject: vi.fn(),
      makeMainBranch: vi.fn(),
      undoVersionUpdate: vi.fn(),
    };
  }
}
