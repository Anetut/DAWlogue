import { ChangeDetectionStrategy, Component, computed, input, output } from "@angular/core";

import type { AppInfo } from "../backend/models/app-info";
import type { ProjectPayload } from "../backend/models/project-payload";
import type { RecentProjectPayload } from "../backend/models/recent-project-payload";
import { ProjectUtils } from "../project/utils/project.utils";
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
  imports: [MenuButton],
  templateUrl: "./header-bar.html",
  styleUrl: "./header-bar.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HeaderBar {
  protected readonly saveShortcut = KeyboardUtils.saveShortcut();
  private static readonly DISK_ONLY_NOTE =
    `Only what is saved to disk counts: changes you have not saved in Ableton (${KeyboardUtils.saveShortcut()}) ` +
    "are not detected.";
  private static readonly CLEAN_UP_ITEM_ID = "clean-up";
  private static readonly CLOSE_PROJECT_ITEM_ID = "close-project";
  private static readonly LOG_FOLDER_ITEM_ID = "log-folder";
  private static readonly USER_GUIDE_ITEM_ID = "user-guide";
  private static readonly LICENSE_ITEM_ID = "license";
  private static readonly REPORT_PROBLEM_ITEM_ID = "report-problem";

  readonly appInfo = input<AppInfo | null>(null);
  readonly project = input<ProjectPayload | null>(null);
  readonly recentProjects = input<RecentProjectPayload[]>([]);
  readonly openProject = output();
  readonly openRecentProject = output<string>(); // the project folder
  readonly removeRecentProject = output<string>(); // the project folder
  readonly createSnapshot = output();
  readonly viewChanges = output();
  readonly viewExternalSamples = output();
  readonly cleanUpHistory = output();
  readonly closeProject = output();
  readonly openLogFolder = output();
  readonly openUserGuide = output();
  readonly openLicenseAndPrivacy = output();
  readonly reportProblem = output();

  protected readonly moreItems = computed((): MenuItem[] => [
    ...(this.project()
      ? [
          { id: HeaderBar.CLEAN_UP_ITEM_ID, label: "Clean up history…" },
          {
            id: HeaderBar.CLOSE_PROJECT_ITEM_ID,
            label: "Close project",
            detail: "Back to the start screen; nothing on disk changes",
          },
        ]
      : []),
    {
      id: HeaderBar.USER_GUIDE_ITEM_ID,
      label: "How to use DAWlogue",
      detail: "The user guide, step by step",
      hasDividerBefore: this.project() !== null,
    },
    {
      id: HeaderBar.LICENSE_ITEM_ID,
      label: "License and privacy",
      detail: "What you may do with the app, and what it stores",
    },
    {
      id: HeaderBar.LOG_FOLDER_ITEM_ID,
      label: "Open log folder",
      detail: "What the app did, to look at when something went wrong",
    },
    {
      id: HeaderBar.REPORT_PROBLEM_ITEM_ID,
      label: "Report a problem…",
      detail: "Email what went wrong, with the logs and screenshots",
    },
  ]);

  protected readonly switcherItems = computed(() =>
    ProjectSwitcherUtils.menuItems(this.recentProjects()),
  );

  protected readonly externalSamplesText = computed(() => {
    const count = this.project()?.status.externalSampleCount ?? 0;
    return count > 0 ? `${FormatUtils.pluralize(count, "sample")} outside the project` : null;
  });

  protected readonly statusBadge = computed((): WorkingStatusBadge | null => {
    const project = this.project();
    if (!project) return null;
    const { headSnapshotId, isModified, changedFileCount, hasTrackedChanges } = project.status;
    const head = ProjectUtils.findSnapshot(project, headSnapshotId);
    const note = HeaderBar.DISK_ONLY_NOTE;
    if (!head) return { text: "No snapshots yet", isModified: true, details: note };
    if (!isModified) {
      return { text: `On ${head.label} · nothing changed on disk`, isModified, details: note };
    }
    if (!hasTrackedChanges) {
      return {
        text: `On ${head.label} · saved again, nothing tracked changed`,
        isModified: false,
        details:
          `The set was saved again in Live, but nothing the app tracks changed since ${head.label}. ` +
          `Live also stores things like the selection and playhead position. ${note}`,
      };
    }
    const changedFiles = FormatUtils.pluralize(changedFileCount, "file");
    return {
      text: `Modified on disk since ${head.label}`,
      isModified,
      details: `${changedFiles} changed since ${head.label}. ${note}`,
    };
  });

  protected onSwitcherItem(itemId: string): void {
    if (itemId === ProjectSwitcherUtils.OPEN_FOLDER_ITEM_ID) this.openProject.emit();
    else this.openRecentProject.emit(itemId);
  }

  protected onMoreItem(itemId: string): void {
    if (itemId === HeaderBar.CLEAN_UP_ITEM_ID) this.cleanUpHistory.emit();
    else if (itemId === HeaderBar.CLOSE_PROJECT_ITEM_ID) this.closeProject.emit();
    else if (itemId === HeaderBar.LOG_FOLDER_ITEM_ID) this.openLogFolder.emit();
    else if (itemId === HeaderBar.USER_GUIDE_ITEM_ID) this.openUserGuide.emit();
    else if (itemId === HeaderBar.LICENSE_ITEM_ID) this.openLicenseAndPrivacy.emit();
    else if (itemId === HeaderBar.REPORT_PROBLEM_ITEM_ID) this.reportProblem.emit();
  }
}
