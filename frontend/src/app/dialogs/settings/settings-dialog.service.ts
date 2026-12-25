import { Injectable, inject } from "@angular/core";

import { AppBackendService } from "../../backend/app/app-backend.service";
import { ProjectStore } from "../../project/project.store";
import { DialogState } from "../../shared/dialog-state/dialog-state";
import { TaskQueue } from "../../shared/task-queue/task-queue";
import { Texts } from "../../shared/texts/texts";
import { ErrorUtils } from "../../shared/utils/error.utils";
import type { PreferenceKey } from "./models/preference-key";
import type { SettingsDialogState } from "./models/settings-dialog-state";

/**
 * The Settings window: the user's preferences, the same for every project. A switch applies at
 * once, like the system's own settings; there is nothing to confirm.
 */
@Injectable({ providedIn: "root" })
export class SettingsDialogService {
  private readonly appBackend = inject(AppBackendService);
  private readonly store = inject(ProjectStore);
  private readonly queue = inject(TaskQueue);
  private readonly dialog = new DialogState<SettingsDialogState>();

  readonly state = this.dialog.state;

  open(): void {
    if (!this.dialog.isOpen) this.dialog.open({ changing: null, errorMessage: null });
  }

  async change(key: PreferenceKey, isOn: boolean): Promise<void> {
    if (this.state()?.changing) return;
    this.dialog.update({ changing: key, errorMessage: null });
    try {
      const preferences = await this.queue.run(Texts.current.activity.changingSetting, () =>
        this.appBackend.updatePreferences({ [key]: isOn }),
      );
      this.store.setPreferences(preferences);
      this.dialog.update({ changing: null });
    } catch (error) {
      this.dialog.update({ changing: null, errorMessage: ErrorUtils.messageOf(error) });
    }
  }

  close(): void {
    if (!this.state()?.changing) this.dialog.close();
  }
}
