import { TestBed } from "@angular/core/testing";

import { TestBackendMocks } from "../testing/test-backend-mocks";
import { TestBackends } from "../testing/test-backends";
import { TestPayloads } from "../testing/test-payloads";
import { ToastService } from "../shared/toasts/toast.service";
import { PreviewActions } from "./preview-actions";
import { ProjectStore } from "./project.store";

describe("PreviewActions", () => {
  let backend: ReturnType<typeof TestBackendMocks.projectActions>;
  let store: ProjectStore;
  let actions: PreviewActions;

  beforeEach(() => {
    backend = TestBackendMocks.projectActions();
    TestBed.configureTestingModule({ providers: [...TestBackends.provide(backend)] });
    store = TestBed.inject(ProjectStore);
    actions = TestBed.inject(PreviewActions);
  });

  function shownToasts(): string[] {
    return TestBed.inject(ToastService)
      .toasts()
      .map((toast) => toast.message);
  }

  describe("audio previews", () => {
    it("changes nothing when the file choice is cancelled", async () => {
      store.setProject(TestPayloads.project());
      backend.choosePreview.mockResolvedValue(null);
      await actions.choosePreview("s1");
      expect(store.selectedSnapshot()?.previewUrl).toBeNull();
      expect(shownToasts()).toEqual([]);
    });

    it("attaches the chosen audio file to a version", async () => {
      store.setProject(TestPayloads.project());
      const snapshot = TestPayloads.snapshot({ previewFileName: "mix.wav", previewUrl: "u" });
      backend.choosePreview.mockResolvedValue(TestPayloads.project({ snapshots: [snapshot] }));
      await actions.choosePreview("s1");
      expect(backend.choosePreview).toHaveBeenCalledWith("s1");
      expect(store.selectedSnapshot()?.previewFileName).toBe("mix.wav");
      expect(shownToasts()).toEqual(["Preview attached: mix.wav"]);
    });

    it("reports where the preview was downloaded", async () => {
      backend.downloadPreview.mockResolvedValue("C:/Users/me/Desktop/mix.wav");
      await actions.downloadPreview("s1");
      expect(backend.downloadPreview).toHaveBeenCalledWith("s1");
      expect(shownToasts()).toEqual(["Preview downloaded to C:/Users/me/Desktop/mix.wav"]);
    });

    it("says nothing when the download is cancelled", async () => {
      backend.downloadPreview.mockResolvedValue(null);
      await actions.downloadPreview("s1");
      expect(shownToasts()).toEqual([]);
    });

    it("removes a preview", async () => {
      const withPreview = TestPayloads.snapshot({ previewFileName: "mix.wav", previewUrl: "u" });
      store.setProject(TestPayloads.project({ snapshots: [withPreview] }));
      backend.removePreview.mockResolvedValue(TestPayloads.project());
      await actions.removePreview("s1");
      expect(backend.removePreview).toHaveBeenCalledWith("s1");
      expect(store.selectedSnapshot()?.previewUrl).toBeNull();
      expect(shownToasts()).toEqual(["Preview removed"]);
    });
  });
});
