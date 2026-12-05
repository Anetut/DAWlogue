import { TestBed } from "@angular/core/testing";

import { BackendService } from "../../backend/backend.service";
import { ToastService } from "../../shared/toasts/toast.service";
import { ExternalSamplesDialogService } from "./external-samples-dialog.service";

describe("ExternalSamplesDialogService", () => {
  const backend = { getExternalSamples: vi.fn() };
  let dialog: ExternalSamplesDialogService;

  beforeEach(() => {
    vi.resetAllMocks();
    TestBed.configureTestingModule({ providers: [{ provide: BackendService, useValue: backend }] });
    dialog = TestBed.inject(ExternalSamplesDialogService);
  });

  it("lists the samples outside the project", async () => {
    const samples = [{ path: "D:/Samples/snare.wav", isMissing: false }];
    backend.getExternalSamples.mockResolvedValue(samples);
    await dialog.open();
    expect(dialog.samples()).toEqual(samples);
    dialog.close();
    expect(dialog.samples()).toBeNull();
  });

  it("says so when they were collected in the meantime", async () => {
    backend.getExternalSamples.mockResolvedValue([]);
    await dialog.open();
    expect(dialog.samples()).toBeNull();
    expect(TestBed.inject(ToastService).toasts()[0]?.message).toBe(
      "Every sample is inside the project folder now.",
    );
  });
});
