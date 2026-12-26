import { Injectable, inject } from "@angular/core";

import { AppBackendService } from "../../backend/app/app-backend.service";
import type { PreferencesChanges } from "../../backend/app/models/preferences-changes";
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
  private nextChange: PreferencesChanges | null = null;

  readonly state = this.dialog.state;

  open(): void {
    if (!this.dialog.isOpen) this.dialog.open({ changing: null, errorMessage: null });
  }

  /** One preference at a time, as the Settings window asks for it. A change asked for while
   * another is on its way (the fader moved with the arrow keys) follows it; only the newest. */
  async change(changes: PreferencesChanges): Promise<void> {
    const key = Object.keys(changes)[0] as PreferenceKey | undefined;
    if (key === undefined) return;
    if (this.state()?.changing) {
      this.nextChange = changes;
      return;
    }
    this.dialog.update({ changing: key, errorMessage: null });
    try {
      const preferences = await this.queue.run(Texts.current.activity.changingSetting, () =>
        this.appBackend.updatePreferences(changes),
      );
      this.store.setPreferences(preferences);
      this.dialog.update({ changing: null });
    } catch (error) {
      this.nextChange = null;
      this.dialog.update({ changing: null, errorMessage: ErrorUtils.messageOf(error) });
      return;
    }
    const next = this.nextChange;
    this.nextChange = null;
    if (next) await this.change(next);
  }

  close(): void {
    if (!this.state()?.changing) this.dialog.close();
  }
}
