import {
  ChangeDetectionStrategy,
  Component,
  computed,
  input,
  linkedSignal,
  output,
} from "@angular/core";

import type { PreferencesChanges } from "../../backend/app/models/preferences-changes";
import type { PreferencesPayload } from "../../backend/app/models/preferences-payload";
import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import type { SettingGroup } from "./models/setting-group";
import type { SettingLink } from "./models/setting-link";
import type { SettingRow } from "./models/setting-row";
import type { SettingSlider } from "./models/setting-slider";
import type { SettingsDialogState } from "./models/settings-dialog-state";

/** The Settings window: on/off switches and faders in groups, then where they are kept. */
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
  /** The open project's DAW, or a general name without a project. */
  readonly dawShortName = input.required<string>();
  /** One preference to change, as the backend takes it. */
  readonly changed = output<PreferencesChanges>();
  /** The export folder row's button: its panel. */
  readonly exportFolderAsked = output();
  readonly closed = output();

  protected readonly texts = Texts.current.settings;

  /** While the fader moves or a number is typed, the minutes shown; the kept value once it
   * changes. */
  private readonly minutesShown = linkedSignal(() => this.preferences().unsavedChangesMinutes);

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
        tag: null,
        isOn: preferences.keepsEverySave,
      },
      {
        key: "followsDaw",
        icon: "replace",
        label: texts.followDaw.label(daw),
        description: texts.followDaw.description(daw),
        tag: null,
        isOn: preferences.followsDaw,
      },
    ];
    const exports: SettingRow = {
      key: "attachesExports",
      icon: "file-audio",
      label: texts.attachExports.label,
      description: texts.attachExports.description(daw),
      tag: null,
      isOn: preferences.attachesExports,
    };
    const groups: SettingGroup[] = [
      { title: texts.savesGroup, rows: saves, sliders: [], note: null, link: null },
      {
        title: texts.exportsGroup,
        rows: [exports],
        sliders: [],
        note: null,
        link: this.exportFolderLink(preferences),
      },
    ];
    const unsaved = this.unsavedChangesGroup(preferences);
    if (unsaved) groups.push(unsaved);
    const background = this.backgroundRows(preferences);
    if (background.length > 0) {
      const quitsOnClose =
        preferences.startsAtLogin === true && preferences.keepsRunningWhenClosed === false;
      groups.push({
        title: texts.backgroundGroup,
        rows: background,
        sliders: [],
        note: quitsOnClose ? texts.startsButQuitsOnClose : null,
        link: null,
      });
    }
    return groups;
  });

  /** Reminders and saving for the user, each on or off; after how long, when either is on.
   * Null where the system doesn't let ReDAWnance see the DAW's window. */
  private unsavedChangesGroup(preferences: PreferencesPayload): SettingGroup | null {
    const reminds = preferences.remindsOfUnsavedChanges;
    const saves = preferences.savesUnsavedChanges;
    if (reminds === null || saves === null) return null;
    const texts = Texts.current.settings;
    const daw = this.dawShortName();
    return {
      title: texts.unsavedChangesGroup(daw),
      rows: [
        {
          key: "remindsOfUnsavedChanges",
          icon: "bell",
          label: texts.remindUnsaved.label,
          description: texts.remindUnsaved.description(daw, saves),
          tag: null,
          isOn: reminds,
        },
        {
          key: "savesUnsavedChanges",
          icon: "zap",
          label: texts.saveUnsaved.label,
          description: texts.saveUnsaved.description(daw),
          tag: texts.experimental,
          isOn: saves,
        },
      ],
      sliders: reminds || saves ? [this.minutesSlider(preferences)] : [],
      note: null,
      link: null,
    };
  }

  /** Where mixes go: the open project's folder (changed in its own panel, per project), else
   * the default. */
  private exportFolderLink(preferences: PreferencesPayload): SettingLink {
    const texts = Texts.current.settings.exportFolder;
    const folder = this.state().exportFolder;
    const byDefault = texts.everyProject(
      preferences.defaultExportFolder,
      preferences.defaultExportFolderIsInProject,
    );
    if (folder === null) {
      return { icon: "folder-open", label: texts.label, description: byDefault, actionLabel: null };
    }
    const where = folder.isInProject
      ? texts.inThisProject(folder.folder)
      : texts.outsideThisProject(folder.folder);
    return {
      icon: "folder-open",
      label: texts.label,
      description: folder.isProjectsOwn ? `${where} ${texts.defaultIs(byDefault)}` : where,
      actionLabel: texts.change,
    };
  }

  private minutesSlider(preferences: PreferencesPayload): SettingSlider {
    const texts = Texts.current.settings.unsavedChangesAfter;
    const minutes = this.minutesShown();
    return {
      key: "unsavedChangesMinutes",
      icon: "clock",
      label: texts.label,
      description: texts.description,
      value: minutes,
      least: preferences.unsavedChangesMinutesLeast,
      most: preferences.unsavedChangesMinutesMost,
      valueLabel: texts.minutes(minutes),
    };
  }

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
        tag: null,
        isOn: preferences.keepsRunningWhenClosed,
      });
    }
    if (preferences.startsAtLogin !== null) {
      rows.push({
        key: "startsAtLogin",
        icon: "power",
        label: texts.startAtLogin.label,
        description: texts.startAtLogin.description,
        tag: null,
        isOn: preferences.startsAtLogin,
      });
    }
    return rows;
  }

  protected toggle(row: SettingRow): void {
    this.changed.emit({ [row.key]: !row.isOn });
  }

  /** While dragging the fader, or typing: only what is shown follows. */
  protected show(slider: SettingSlider, event: Event): void {
    const value = SettingsDialog.valueOf(event);
    if (value !== null) this.minutesShown.set(SettingsDialog.clamp(slider, value));
  }

  /** The fader let go, an arrow key, or Enter or leaving the number field: keep it. A typed
   * number outside the range is pulled into it; an empty field goes back to what was kept. */
  protected keep(slider: SettingSlider, event: Event): void {
    const kept = this.preferences().unsavedChangesMinutes;
    const typed = SettingsDialog.valueOf(event);
    const value = typed === null ? kept : SettingsDialog.clamp(slider, typed);
    this.minutesShown.set(value);
    const field = event.target as HTMLInputElement;
    field.value = String(value); // also when the number shown stays the same: "75" becomes "60"
    if (value !== kept) this.changed.emit({ unsavedChangesMinutes: value });
  }

  private static valueOf(event: Event): number | null {
    const value = (event.target as HTMLInputElement).valueAsNumber;
    return Number.isFinite(value) ? Math.round(value) : null;
  }

  private static clamp(slider: SettingSlider, value: number): number {
    return Math.min(slider.most, Math.max(slider.least, value));
  }
}
