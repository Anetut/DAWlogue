import { Injectable, inject } from "@angular/core";

import { ProjectBackendService } from "../../backend/project/project-backend.service";
import type { ExternalSamplePayload } from "../../backend/project/models/external-sample-payload";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { ToastService } from "../../shared/toasts/toast.service";
import { ErrorUtils } from "../../shared/utils/error.utils";
import { Texts } from "../../shared/texts/texts";

/** Opens the list of samples outside the project, fetched fresh from the set on disk. */
@Injectable({ providedIn: "root" })
export class ExternalSamplesDialogService {
  private readonly projectBackend = inject(ProjectBackendService);
  private readonly toasts = inject(ToastService);
  private readonly dialog = new DialogState<ExternalSamplePayload[]>();

  /** The samples the open dialog lists, or null when it is closed. */
  readonly samples = this.dialog.state;

  async open(): Promise<void> {
    if (this.dialog.isOpen) return;
    try {
      const samples = await this.projectBackend.getExternalSamples();
      if (samples.length === 0) {
        this.toasts.show(Texts.current.projectFilesDialog.allSamplesInside, "success");
        return;
      }
      this.dialog.open(samples);
    } catch (error) {
      this.toasts.show(ErrorUtils.messageOf(error), "error");
    }
  }

  close(): void {
    this.dialog.close();
  }
}
