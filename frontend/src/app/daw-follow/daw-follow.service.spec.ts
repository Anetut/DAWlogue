import { TestBed } from "@angular/core/testing";

import type { OpenedProjectPayload } from "../backend/project/models/opened-project-payload";
import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { TestBackends } from "../testing/test-backends";
import { TestPayloads } from "../testing/test-payloads";
import { TourService } from "../tour/tour.service";
import { DawFollowService } from "./daw-follow.service";

describe("DawFollowService", () => {
  const beat = TestPayloads.project({ name: "Beat Project", folder: "D:/Music/Beat Project" });
  const backend = {
    getNewProject: vi.fn(),
    openRecentProject: vi.fn(),
    getRecentProjects: vi.fn(),
    startTour: vi.fn(),
  };
  let store: ProjectStore;
  let follow: DawFollowService;

  const opened = (overrides: Partial<OpenedProjectPayload> = {}): OpenedProjectPayload => ({
    folder: "D:/Music/Beat Project",
    name: "Beat Project",
    hasHistory: true,
    dawShortName: "Ableton",
    ...overrides,
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getNewProject.mockResolvedValue(null);
    backend.openRecentProject.mockResolvedValue(beat);
    backend.getRecentProjects.mockResolvedValue([]);
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    store.setProject(TestPayloads.project()); // Song Project
    follow = TestBed.inject(DawFollowService);
  });

  it("switches to a project with a history right away, and says so", async () => {
    follow.projectOpened(opened(), true);
    await vi.waitFor(() => {
      expect(store.project()?.name).toBe("Beat Project");
    });
    expect(backend.openRecentProject).toHaveBeenCalledWith("D:/Music/Beat Project");
    expect(follow.offer()).toBeNull();
    expect(shownToasts()).toContain("Ableton opened Beat Project, so ReDAWnance switched to it.");
  });

  it("stays on the tour's sample song while the tour runs", async () => {
    backend.startTour.mockResolvedValue(TestPayloads.project());
    await TestBed.inject(TourService).start();
    follow.projectOpened(opened(), true);
    expect(backend.openRecentProject).not.toHaveBeenCalled();
    expect(follow.offer()).toBeNull();
  });

  it("offers a song without a history instead of starting one by itself", () => {
    follow.projectOpened(opened({ hasHistory: false }), true);
    expect(follow.offer()?.name).toBe("Beat Project");
    expect(backend.openRecentProject).not.toHaveBeenCalled();
  });

  it("offers instead of switching while a dialog or delete mode is open", () => {
    follow.projectOpened(opened(), false);
    expect(follow.offer()?.folder).toBe("D:/Music/Beat Project");
    expect(backend.openRecentProject).not.toHaveBeenCalled();
  });

  it("switches when the offer is taken, and forgets it when dismissed", async () => {
    follow.projectOpened(opened({ hasHistory: false }), true);
    await follow.acceptOffer();
    expect(backend.openRecentProject).toHaveBeenCalledWith("D:/Music/Beat Project");
    expect(follow.offer()).toBeNull();
    follow.projectOpened(opened({ hasHistory: false }), true);
    follow.dismissOffer();
    expect(follow.offer()).toBeNull();
  });

  it("does nothing for the project already open", () => {
    follow.projectOpened(opened({ folder: TestPayloads.project().folder }), true);
    expect(follow.offer()).toBeNull();
    expect(backend.openRecentProject).not.toHaveBeenCalled();
  });
});
