import { TestBed } from "@angular/core/testing";

import type { ExportNoticePayload } from "../backend/history/models/export-notice-payload";
import { SettingsDialogService } from "../dialogs/settings/settings-dialog.service";
import { ProjectStore } from "../project/project.store";
import type { Toast } from "../shared/toasts/models/toast";
import { ToastService } from "../shared/toasts/toast.service";
import { TestBackends } from "../testing/test-backends";
import { TestPayloads } from "../testing/test-payloads";
import { ExportNoticeService } from "./export-notice.service";

describe("ExportNoticeService", () => {
  const withMix = TestPayloads.project({
    snapshots: [TestPayloads.snapshot({ previewFileName: "Song.wav" })],
  });
  const backend = {
    getProject: vi.fn(),
    attachExport: vi.fn(),
    removePreview: vi.fn(),
    getExportFolder: vi.fn(),
  };
  let toasts: ToastService;

  function exportFound(notice: Partial<ExportNoticePayload>): void {
    const detail: ExportNoticePayload = {
      kind: "attached",
      snapshotId: "s1",
      exportPath: "C:/Music/Song Project/Exports/Song.wav",
      exportFolderTip: null,
      ...notice,
    };
    TestBed.inject(ExportNoticeService).exportFound(new CustomEvent("x", { detail }));
  }

  async function shownToast(): Promise<Toast> {
    let shown: Toast | undefined;
    await vi.waitFor(() => {
      shown = toasts.toasts().at(-1);
      expect(shown).toBeDefined();
    });
    if (!shown) throw new Error("no toast");
    return shown;
  }

  function press(toast: Toast, label: string): void {
    const action = toast.actions.find((each) => each.label === label);
    if (!action) throw new Error(`no ${label} button`);
    toasts.act(toast.id, action);
  }

  beforeEach(() => {
    vi.resetAllMocks();
    backend.getProject.mockResolvedValue(withMix);
    backend.attachExport.mockResolvedValue(withMix);
    backend.removePreview.mockResolvedValue(TestPayloads.project());
    backend.getExportFolder.mockResolvedValue(null);
    TestBed.configureTestingModule({ providers: TestBackends.provide(backend) });
    TestBed.inject(ProjectStore).setProject(TestPayloads.project());
    toasts = TestBed.inject(ToastService);
  });

  it("says a mix was attached by itself, shows it, and can undo it", async () => {
    exportFound({ kind: "attached" });
    const toast = await shownToast();
    expect(toast.message).toBe("Song.wav attached to v1.0");
    expect(TestBed.inject(ProjectStore).project()?.snapshots[0]?.previewFileName).toBe("Song.wav");
    press(toast, "Undo");
    await vi.waitFor(() => {
      expect(backend.removePreview).toHaveBeenCalledWith("s1");
    });
  });

  it("says once where mixes stay out of the history, after one exported elsewhere", async () => {
    exportFound({
      kind: "attached",
      exportPath: "C:/Music/Song Project/Song.wav",
      exportFolderTip: "Exports",
    });
    const toast = await shownToast();
    expect(toast.message).toBe(
      "Song.wav attached to v1.0. Tip: export into Exports to keep mixes out of your versions (see Settings).",
    );
  });

  it("asks when Live had unsaved changes, and attaches only when told", async () => {
    exportFound({ kind: "askUnsaved" });
    const toast = await shownToast();
    expect(toast.message).toBe(
      "Song.wav was exported with changes not saved in Ableton. Attach it to v1.0 anyway?",
    );
    expect(backend.attachExport).not.toHaveBeenCalled();
    press(toast, "Attach");
    await vi.waitFor(() => {
      expect(backend.attachExport).toHaveBeenCalledWith(
        "s1",
        "C:/Music/Song Project/Exports/Song.wav",
      );
    });
  });

  it("keeps a question on screen until it is answered", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      exportFound({ kind: "askUnknown" });
      const toast = await shownToast();
      vi.advanceTimersByTime(60 * 60 * 1000);
      expect(toasts.toasts()).toContain(toast);
      press(toast, "Ignore");
      expect(toasts.toasts()).toEqual([]);
      expect(backend.attachExport).not.toHaveBeenCalled();
    } finally {
      vi.useRealTimers();
    }
  });

  it("offers the way to Settings on a question, to turn the questions off", async () => {
    exportFound({ kind: "askUnknown" });
    const toast = await shownToast();
    press(toast, "Settings");
    expect(TestBed.inject(SettingsDialogService).state()).not.toBeNull();
    expect(toasts.toasts()).toContain(toast); // still there to answer after Settings
  });

  it("asks before replacing audio the version has already", async () => {
    exportFound({ kind: "askReplace" });
    const toast = await shownToast();
    expect(toast.message).toBe("v1.0 has audio already. Replace it with Song.wav?");
    expect(toast.actions.map((action) => action.label)).toEqual([
      "Use new mix",
      "Keep old mix",
      "Settings",
    ]);
  });
});
