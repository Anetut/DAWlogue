import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { AppInfo } from "../backend/app/models/app-info";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import { ProjectUtils } from "../project/utils/project.utils";
import { Icon } from "../shared/icon/icon";
import { MenuButton } from "../shared/menu-button/menu-button";
import type { MenuItem } from "../shared/menu-button/models/menu-item";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";
import type { WorkingStatusBadge } from "./models/working-status-badge";
import { ProjectSwitcherUtils } from "./utils/project-switcher.utils";
import { Texts } from "../shared/texts/texts";
import { FormatUtils } from "../shared/utils/format.utils";

/**
 * Top bar: app name, the project (click it to switch to a recent one), where the working project
 * stands, and the main actions.
 */
@Component({
  selector: "app-header-bar",
  imports: [Icon, MenuButton],
  templateUrl: "./header-bar.html",
  styleUrl: "./header-bar.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HeaderBar {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  private static readonly SHOW_FOLDER_ITEM_ID = "show-folder";
  private static readonly CLEAN_UP_ITEM_ID = "clean-up";
  private static readonly UNUSED_AUDIO_ITEM_ID = "unused-audio";
  private static readonly TIDY_UP_SAVES_ITEM_ID = "tidy-up-saves";
  private static readonly DELETE_SAVES_ITEM_ID = "delete-saves";
  private static readonly KEEP_EVERY_SAVE_ITEM_ID = "keep-every-save";
  private static readonly FOLLOW_DAW_ITEM_ID = "follow-daw";
  private static readonly START_AT_LOGIN_ITEM_ID = "start-at-login";
  private static readonly NAMED_FILES_IN_USE = 3;
  private static readonly CLOSE_PROJECT_ITEM_ID = "close-project";
  private static readonly DELETE_HISTORY_ITEM_ID = "delete-history";
  private static readonly LOG_FOLDER_ITEM_ID = "log-folder";
  private static readonly USER_GUIDE_ITEM_ID = "user-guide";
  private static readonly LICENSE_ITEM_ID = "license";
  private static readonly REPORT_PROBLEM_ITEM_ID = "report-problem";

  readonly appInfo = input<AppInfo | null>(null);
  readonly project = input<ProjectPayload | null>(null);
  readonly recentProjects = input<RecentProjectPayload[]>([]);
  /** "Save snapshot" was clicked and the changes are being worked out before its dialog opens. */
  readonly isPreparingSnapshot = input(false);
  readonly keepsEverySave = input(true);
  readonly followsDaw = input(true);
  /** null where the system doesn't offer starting at login: no menu item then. */
  readonly startsAtLogin = input<boolean | null>(null);
  /** What the app is doing, while it takes a moment (TaskQueue); null otherwise. */
  readonly activity = input<string | null>(null);
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder
  readonly createSnapshot = output();
  readonly openInDaw = output(); // the set in the project folder, in the project's DAW
  readonly toggleKeepEverySave = output();
  readonly toggleFollowDaw = output();
  readonly toggleStartAtLogin = output();
  readonly viewChanges = output();
  readonly viewExternalSamples = output();
  readonly showProjectFolder = output();
  readonly cleanUpHistory = output();
  readonly reviewUnusedAudio = output();
  readonly tidyUpSaves = output();
  readonly deleteSaves = output();
  readonly deleteProjectHistory = output();
  readonly closeProject = output();
  readonly openLogFolder = output();
  readonly openUserGuide = output();
  readonly openLicenseAndPrivacy = output();
  readonly reportProblem = output();

  /** Only while a project is open. */
  private static readonly PROJECT_ITEMS: MenuItem[] = [
    {
      id: HeaderBar.CLEAN_UP_ITEM_ID,
      ...Texts.current.header.cleanUp,
      icon: "clean-up",
    },
    {
      id: HeaderBar.UNUSED_AUDIO_ITEM_ID,
      ...Texts.current.header.unusedAudio,
      icon: "file-audio",
    },
    {
      id: HeaderBar.TIDY_UP_SAVES_ITEM_ID,
      ...Texts.current.header.tidyUpSaves,
      icon: "clock",
    },
    {
      id: HeaderBar.DELETE_SAVES_ITEM_ID,
      ...Texts.current.header.deleteSaves,
      icon: "delete",
    },
    {
      id: HeaderBar.CLOSE_PROJECT_ITEM_ID,
      ...Texts.current.header.closeProject,
      icon: "close-project",
      hasDividerBefore: true,
    },
    {
      id: HeaderBar.DELETE_HISTORY_ITEM_ID,
      ...Texts.current.header.deleteHistory,
      icon: "delete",
      isDangerous: true,
    },
  ];
  /** The Help menu, always there: help first, then what to do when something went wrong. */
  private static readonly HELP_ITEMS: MenuItem[] = [
    {
      id: HeaderBar.USER_GUIDE_ITEM_ID,
      ...Texts.current.header.userGuide,
      icon: "user-guide",
    },
    {
      id: HeaderBar.LICENSE_ITEM_ID,
      ...Texts.current.header.licenseAndPrivacy,
      icon: "license",
    },
    {
      id: HeaderBar.LOG_FOLDER_ITEM_ID,
      ...Texts.current.header.logFolder,
      icon: "log-folder",
      hasDividerBefore: true,
    },
    {
      id: HeaderBar.REPORT_PROBLEM_ITEM_ID,
      ...Texts.current.header.reportProblem,
      icon: "report-problem",
    },
  ];

  protected readonly helpItems = HeaderBar.HELP_ITEMS;
  /** The Project menu: what you do with the open project, ending with closing and deleting. */
  protected readonly projectItems = computed((): MenuItem[] => [
    this.showFolderItem(),
    this.keepEverySaveItem(),
    this.followDawItem(),
    ...this.startAtLoginItems(),
    ...HeaderBar.PROJECT_ITEMS,
  ]);

  protected readonly switcherItems = computed(() =>
    ProjectSwitcherUtils.menuItems(this.recentProjects()),
  );

  /** Files the DAW holds open: snapshots record them as pending and store them later. */
  protected readonly filesInUse = computed(() => {
    const project = this.project();
    const files = project?.status.filesInUse ?? [];
    if (!project || files.length === 0) return null;
    const daw = project.daw.shortName;
    const shown = files.slice(0, HeaderBar.NAMED_FILES_IN_USE).join(", ");
    const hasMore = files.length > HeaderBar.NAMED_FILES_IN_USE;
    const header = Texts.current.header;
    return {
      text: header.filesInUse(files.length),
      shortText: header.filesInUseShort(files.length),
      count: files.length,
      details: header.filesInUseDetails(daw, shown, hasMore),
    };
  });

  protected readonly activityText = computed(() => {
    const activity = this.activity();
    return activity === null ? null : Texts.current.activity.running(activity);
  });

  protected readonly externalSamples = computed(() => {
    const count = this.project()?.status.externalSampleCount ?? 0;
    if (count === 0) return null;
    const header = Texts.current.header;
    return {
      text: header.samplesOutside(count),
      shortText: header.samplesOutsideShort(count),
      count,
    };
  });

  protected readonly statusBadge = computed((): WorkingStatusBadge | null => {
    const project = this.project();
    if (!project) return null;
    const { headSnapshotId, isModified, changedFileCount, hasTrackedChanges } = project.status;
    const head = ProjectUtils.findSnapshot(project, headSnapshotId);
    const note = HeaderBar.diskOnlyNote(project.daw.shortName);
    const header = Texts.current.header;
    if (!head) return { text: header.noSnapshotsYet, isModified: true, details: note };
    const isSave = head.kind === "save";
    const daw = project.daw.shortName;
    const name = isSave
      ? head.isTip
        ? header.latestSave
        : header.aSave
      : SnapshotNameUtils.nameOf(head);
    if (!isModified) {
      return isSave
        ? {
            text: header.onSave(name, FormatUtils.formatRelativeTime(head.createdAt)),
            isModified,
            details: header.keptWhenSaved(SnapshotNameUtils.nameOf(head), daw, note),
          }
        : { text: header.nothingChangedSince(name), isModified, details: note };
    }
    if (!hasTrackedChanges) {
      return {
        text: header.savedAgain(name),
        isModified: false,
        details: header.savedAgainDetails(daw, name, note),
      };
    }
    const changedFiles = Texts.current.common.files(changedFileCount);
    return {
      text: header.modifiedSince(name),
      isModified,
      details: header.modifiedDetails(changedFiles, name, note),
    };
  });

  /** Checked while every save in the DAW is kept; the same for every project. */
  /** Checked while the window switches to the project opened in the DAW. */
  private followDawItem(): MenuItem {
    const header = Texts.current.header;
    const daw = this.project()?.daw.shortName ?? header.musicProgramFallbackName;
    return {
      id: HeaderBar.FOLLOW_DAW_ITEM_ID,
      ...header.followDaw(this.followsDaw(), daw),
      icon: "replace",
      isCurrent: this.followsDaw(),
    };
  }

  /** Checked while DAWlogue starts at login; none where the system doesn't offer it. */
  private startAtLoginItems(): MenuItem[] {
    const startsAtLogin = this.startsAtLogin();
    if (startsAtLogin === null) return [];
    return [
      {
        id: HeaderBar.START_AT_LOGIN_ITEM_ID,
        ...Texts.current.header.startAtLogin(startsAtLogin),
        icon: "zap",
        isCurrent: startsAtLogin,
      },
    ];
  }

  private keepEverySaveItem(): MenuItem {
    const header = Texts.current.header;
    const daw = this.project()?.daw.shortName ?? header.musicProgramFallbackName;
    return {
      id: HeaderBar.KEEP_EVERY_SAVE_ITEM_ID,
      ...header.keepEverySave(this.keepsEverySave(), daw),
      icon: "save",
      isCurrent: this.keepsEverySave(),
      hasDividerBefore: true,
    };
  }

  /** Named like the system's own file manager, so it reads as the familiar action. */
  private showFolderItem(): MenuItem {
    const header = Texts.current.header;
    return {
      id: HeaderBar.SHOW_FOLDER_ITEM_ID,
      ...header.showIn(this.appInfo()?.fileManagerName ?? header.fileManagerFallbackName),
      icon: "folder-open",
    };
  }

  private static diskOnlyNote(dawShortName: string): string {
    return Texts.current.header.onlyWhatIsSavedCounts(dawShortName, KeyboardUtils.saveShortcut());
  }

  protected onSwitcherItem(itemId: string): void {
    if (itemId === ProjectSwitcherUtils.CURRENT_PROJECT_ITEM_ID) return; // already open
    if (itemId === ProjectSwitcherUtils.OPEN_FOLDER_ITEM_ID) this.openProject.emit();
    else this.openRecentProject.emit(itemId);
  }

  /** Both menus' items: their ids never clash. */
  protected onMenuItem(itemId: string): void {
    if (itemId === HeaderBar.SHOW_FOLDER_ITEM_ID) this.showProjectFolder.emit();
    else if (itemId === HeaderBar.CLEAN_UP_ITEM_ID) this.cleanUpHistory.emit();
    else if (itemId === HeaderBar.UNUSED_AUDIO_ITEM_ID) this.reviewUnusedAudio.emit();
    else if (itemId === HeaderBar.TIDY_UP_SAVES_ITEM_ID) this.tidyUpSaves.emit();
    else if (itemId === HeaderBar.DELETE_SAVES_ITEM_ID) this.deleteSaves.emit();
    else if (itemId === HeaderBar.KEEP_EVERY_SAVE_ITEM_ID) this.toggleKeepEverySave.emit();
    else if (itemId === HeaderBar.FOLLOW_DAW_ITEM_ID) this.toggleFollowDaw.emit();
    else if (itemId === HeaderBar.START_AT_LOGIN_ITEM_ID) this.toggleStartAtLogin.emit();
    else if (itemId === HeaderBar.CLOSE_PROJECT_ITEM_ID) this.closeProject.emit();
    else if (itemId === HeaderBar.DELETE_HISTORY_ITEM_ID) this.deleteProjectHistory.emit();
    else if (itemId === HeaderBar.LOG_FOLDER_ITEM_ID) this.openLogFolder.emit();
    else if (itemId === HeaderBar.USER_GUIDE_ITEM_ID) this.openUserGuide.emit();
    else if (itemId === HeaderBar.LICENSE_ITEM_ID) this.openLicenseAndPrivacy.emit();
    else if (itemId === HeaderBar.REPORT_PROBLEM_ITEM_ID) this.reportProblem.emit();
  }
}
