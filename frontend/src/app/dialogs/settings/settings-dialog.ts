import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { AppInfo } from "../../backend/app/models/app-info";
import type { PreferencesPayload } from "../../backend/app/models/preferences-payload";
import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { PreferenceKey } from "./models/preference-key";
import type { SettingGroup } from "./models/setting-group";
import type { SettingRow } from "./models/setting-row";
import type { SettingsDialogState } from "./models/settings-dialog-state";

/** The Settings window: on/off switches in groups, then where they are kept and the version. */
@Component({
  selector: "app-settings-dialog",
  imports: [Icon, ModalDialog],
  templateUrl: "./settings-dialog.html",
  styleUrl: "./settings-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SettingsDialog {
  readonly state = input.required<SettingsDialogState>();
  readonly preferences = input.required<PreferencesPayload>();
  readonly appInfo = input<AppInfo | null>(null);
  /** The open project's DAW, or a general name without a project. */
  readonly dawShortName = input.required<string>();
  readonly changed = output<{ key: PreferenceKey; isOn: boolean }>();
  readonly closed = output();

  protected readonly texts = Texts.current.settings;

  protected readonly groups = computed((): SettingGroup[] => {
    const texts = Texts.current.settings;
    const preferences = this.preferences();
    const daw = this.dawShortName();
    const saves: SettingRow[] = [
      {
        key: "keepsEverySave",
        icon: "save",
        label: texts.keepEverySave.label,
        description: texts.keepEverySave.description(daw),
        isOn: preferences.keepsEverySave,
      },
      {
        key: "followsDaw",
        icon: "replace",
        label: texts.followDaw.label(daw),
        description: texts.followDaw.description(daw),
        isOn: preferences.followsDaw,
      },
    ];
    const groups: SettingGroup[] = [{ title: texts.savesGroup, rows: saves, note: null }];
    const background = this.backgroundRows(preferences);
    if (background.length > 0) {
      const quitsOnClose =
        preferences.startsAtLogin === true && preferences.keepsRunningWhenClosed === false;
      groups.push({
        title: texts.backgroundGroup,
        rows: background,
        note: quitsOnClose ? texts.startsButQuitsOnClose : null,
      });
    }
    return groups;
  });

  protected readonly version = computed(() => {
    const info = this.appInfo();
    return info ? Texts.current.settings.version(info.name, info.version) : null;
  });

  /** Each only where the system offers it: no tray on Linux, no login start on some systems. */
  private backgroundRows(preferences: PreferencesPayload): SettingRow[] {
    const texts = Texts.current.settings;
    const rows: SettingRow[] = [];
    if (preferences.keepsRunningWhenClosed !== null) {
      rows.push({
        key: "keepsRunningWhenClosed",
        icon: "moon",
        label: texts.keepRunning.label,
        description: texts.keepRunning.description(this.dawShortName()),
        isOn: preferences.keepsRunningWhenClosed,
      });
    }
    if (preferences.startsAtLogin !== null) {
      rows.push({
        key: "startsAtLogin",
        icon: "power",
        label: texts.startAtLogin.label,
        description: texts.startAtLogin.description,
        isOn: preferences.startsAtLogin,
      });
    }
    return rows;
  }

  protected toggle(row: SettingRow): void {
    this.changed.emit({ key: row.key, isOn: !row.isOn });
  }
}
