import { TestBed } from "@angular/core/testing";

import { ProjectStore } from "../project/project.store";
import { ToastService } from "../shared/toasts/toast.service";
import { TestBackends } from "../testing/test-backends";
import { TestPayloads } from "../testing/test-payloads";
import { TourService } from "./tour.service";

describe("TourService", () => {
  const song = TestPayloads.project({
    name: "Night Drive",
    folder: "C:/Temp/ReDAWnance tour/Night Drive",
    snapshots: [
      TestPayloads.snapshot({ id: "v11", label: "v1.1" }),
      TestPayloads.snapshot({ id: "v10", label: "v1.0" }),
    ],
  });
  const mine = TestPayloads.project({ name: "My Song", folder: "D:/My Song" });
  const backend = {
    startTour: vi.fn(),
    endTour: vi.fn(),
    closeTourOffer: vi.fn(),
    getRecentProjects: vi.fn(),
  };
  let store: ProjectStore;
  let tour: TourService;

  beforeEach(() => {
    vi.resetAllMocks();
    backend.startTour.mockResolvedValue(song);
    backend.endTour.mockResolvedValue(mine);
    backend.closeTourOffer.mockResolvedValue(undefined);
    backend.getRecentProjects.mockResolvedValue([TestPayloads.recentProject()]);
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    store = TestBed.inject(ProjectStore);
    store.setProject(mine);
    store.setDetailsPanelCollapsed(true);
    tour = TestBed.inject(TourService);
  });

  it("opens the sample song on the first step, with the details panel open", async () => {
    tour.setOffered(true);
    await tour.start();
    expect(store.project()?.name).toBe("Night Drive");
    expect(tour.index()).toBe(0);
    expect(tour.step()?.id).toBe("welcome");
    expect(store.isDetailsPanelCollapsed()).toBe(false);
    expect(tour.isOffered()).toBe(false);
  });

  it("goes through the steps, selecting the version a step shows", async () => {
    await tour.start();
    tour.back(); // nothing before the first
    expect(tour.index()).toBe(0);
    tour.next();
    tour.next();
    expect(tour.step()?.id).toBe("details");
    expect(store.selectedSnapshotId()).toBe("v10");
    tour.back();
    expect(tour.step()?.id).toBe("history");
  });

  it("puts back the project open before when skipped, and the panel as it was", async () => {
    await tour.start();
    await tour.end();
    expect(tour.isRunning()).toBe(false);
    expect(store.project()?.name).toBe("My Song");
    expect(store.isDetailsPanelCollapsed()).toBe(true);
    expect(store.recentProjects()).toHaveLength(1);
  });

  it("ends after the last step, back on the start screen when nothing was open", async () => {
    backend.endTour.mockResolvedValue(null);
    await tour.start();
    tour.steps.forEach(() => tour.next());
    await vi.waitFor(() => expect(backend.endTour).toHaveBeenCalledOnce());
    await vi.waitFor(() => expect(store.project()).toBeNull());
  });

  it("says why when the sample song can't be made", async () => {
    backend.startTour.mockRejectedValue(new Error("No room for the sample song"));
    await tour.start();
    expect(tour.isRunning()).toBe(false);
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toBe("No room for the sample song");
  });

  it("stops offering it when turned down", async () => {
    tour.setOffered(true);
    await tour.turnDownOffer();
    expect(tour.isOffered()).toBe(false);
    expect(backend.closeTourOffer).toHaveBeenCalledOnce();
  });
});
