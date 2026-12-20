import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { AppInfo } from "../backend/models/app-info";
import type { ProjectPayload } from "../backend/models/project-payload";
import type { RecentProjectPayload } from "../backend/models/recent-project-payload";
import { ProjectUtils } from "../project/utils/project.utils";
import { Icon } from "../shared/icon/icon";
import { MenuButton } from "../shared/menu-button/menu-button";
import type { MenuItem } from "../shared/menu-button/models/menu-item";
import { FormatUtils } from "../shared/utils/format.utils";
import { KeyboardUtils } from "../shared/utils/keyboard.utils";
import type { WorkingStatusBadge } from "./models/working-status-badge";
import { ProjectSwitcherUtils } from "./utils/project-switcher.utils";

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
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder
  readonly createSnapshot = output();
  readonly openInDaw = output(); // the set in the project folder, in the project's DAW
  readonly viewChanges = output();
  readonly viewExternalSamples = output();
  readonly showProjectFolder = output();
  readonly cleanUpHistory = output();
  readonly reviewUnusedAudio = output();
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
      label: "Clean up history…",
      icon: "clean-up",
      hint: "Delete versions you no longer need, to free disk space",
    },
    {
      id: HeaderBar.UNUSED_AUDIO_ITEM_ID,
      label: "Unused audio…",
      icon: "file-audio",
      hint: "Audio files no set uses, such as clips left behind by Consolidate: to the Recycle Bin",
    },
    {
      id: HeaderBar.CLOSE_PROJECT_ITEM_ID,
      label: "Close project",
      icon: "close-project",
      hint: "Back to the start screen; nothing on disk changes",
      hasDividerBefore: true,
    },
    {
      id: HeaderBar.DELETE_HISTORY_ITEM_ID,
      label: "Delete project history…",
      icon: "delete",
      hint: "Stop keeping versions of this project: its history goes to the Recycle Bin",
      isDangerous: true,
    },
  ];
  /** The Help menu, always there: help first, then what to do when something went wrong. */
  private static readonly HELP_ITEMS: MenuItem[] = [
    {
      id: HeaderBar.USER_GUIDE_ITEM_ID,
      label: "How to use DAWlogue",
      icon: "user-guide",
      hint: "The user guide, step by step",
    },
    {
      id: HeaderBar.LICENSE_ITEM_ID,
      label: "License and privacy",
      icon: "license",
      hint: "What you may do with the app, and what it stores",
    },
    {
      id: HeaderBar.LOG_FOLDER_ITEM_ID,
      label: "Open log folder",
      icon: "log-folder",
      hint: "What the app did, to look at when something went wrong",
      hasDividerBefore: true,
    },
    {
      id: HeaderBar.REPORT_PROBLEM_ITEM_ID,
      label: "Report a problem…",
      icon: "report-problem",
      hint: "Email what went wrong, with the logs and screenshots",
    },
  ];

  protected readonly helpItems = HeaderBar.HELP_ITEMS;
  /** The Project menu: what you do with the open project, ending with closing and deleting. */
  protected readonly projectItems = computed((): MenuItem[] => [
    this.showFolderItem(),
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
    const more = files.length > HeaderBar.NAMED_FILES_IN_USE ? " and more" : "";
    return {
      text: `${FormatUtils.pluralize(files.length, "file")} in use`,
      details:
        `${daw} has ${shown}${more} open (it keeps new recordings and consolidated clips open ` +
        "until the set is closed), so the app can't read them yet. You can still save " +
        `snapshots: these files are added by themselves once ${daw} lets go of them.`,
    };
  });

  protected readonly externalSamplesText = computed(() => {
    const count = this.project()?.status.externalSampleCount ?? 0;
    return count > 0 ? `${FormatUtils.pluralize(count, "sample")} outside the project` : null;
  });

  protected readonly statusBadge = computed((): WorkingStatusBadge | null => {
    const project = this.project();
    if (!project) return null;
    const { headSnapshotId, isModified, changedFileCount, hasTrackedChanges } = project.status;
    const head = ProjectUtils.findSnapshot(project, headSnapshotId);
    const note = HeaderBar.diskOnlyNote(project.daw.shortName);
    if (!head) return { text: "No snapshots yet", isModified: true, details: note };
    if (!isModified) {
      return { text: `On ${head.label} · nothing changed on disk`, isModified, details: note };
    }
    if (!hasTrackedChanges) {
      return {
        text: `On ${head.label} · saved again, nothing tracked changed`,
        isModified: false,
        details:
          `The set was saved again in ${project.daw.shortName}, but nothing the app tracks changed ` +
          `since ${head.label}. It also stores things like the selection and playhead position. ${note}`,
      };
    }
    const changedFiles = FormatUtils.pluralize(changedFileCount, "file");
    return {
      text: `Modified on disk since ${head.label}`,
      isModified,
      details: `${changedFiles} changed since ${head.label}. ${note}`,
    };
  });

  /** Named like the system's own file manager, so it reads as the familiar action. */
  private showFolderItem(): MenuItem {
    return {
      id: HeaderBar.SHOW_FOLDER_ITEM_ID,
      label: `Show in ${this.appInfo()?.fileManagerName ?? "file manager"}`,
      icon: "folder-open",
      hint: "Open the project folder, with its sets, samples and recordings",
    };
  }

  private static diskOnlyNote(dawShortName: string): string {
    return (
      `Only what is saved to disk counts: changes you have not saved in ${dawShortName} ` +
      `(${KeyboardUtils.saveShortcut()}) are not detected.`
    );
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
    else if (itemId === HeaderBar.CLOSE_PROJECT_ITEM_ID) this.closeProject.emit();
    else if (itemId === HeaderBar.DELETE_HISTORY_ITEM_ID) this.deleteProjectHistory.emit();
    else if (itemId === HeaderBar.LOG_FOLDER_ITEM_ID) this.openLogFolder.emit();
    else if (itemId === HeaderBar.USER_GUIDE_ITEM_ID) this.openUserGuide.emit();
    else if (itemId === HeaderBar.LICENSE_ITEM_ID) this.openLicenseAndPrivacy.emit();
    else if (itemId === HeaderBar.REPORT_PROBLEM_ITEM_ID) this.reportProblem.emit();
  }
}
