import { Injectable, inject, signal } from "@angular/core";

import { BackendService } from "../backend/backend.service";
import type { ExternalSamplePayload } from "../backend/models/external-sample-payload";
import { ToastService } from "../shared/toasts/toast.service";

/** Opens the list of samples outside the project, fetched fresh from the set on disk. */
@Injectable({ providedIn: "root" })
export class ExternalSamplesDialogService {
  private readonly backend = inject(BackendService);
  private readonly toasts = inject(ToastService);
  private readonly openSamples = signal<ExternalSamplePayload[] | null>(null);

  /** The samples the open dialog lists, or null when it is closed. */
  readonly samples = this.openSamples.asReadonly();

  async open(): Promise<void> {
    if (this.openSamples()) return;
    try {
      const samples = await this.backend.getExternalSamples();
      if (samples.length === 0) {
        this.toasts.show("Every sample is inside the project folder now.", "success");
        return;
      }
      this.openSamples.set(samples);
    } catch (error) {
      this.toasts.show(error instanceof Error ? error.message : String(error), "error");
    }
  }

  close(): void {
    this.openSamples.set(null);
  }
}
