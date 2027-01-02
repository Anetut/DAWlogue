import type { AppInfo } from "../../backend/app/models/app-info";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";
import { Texts } from "../../shared/texts/texts";

/**
 * The header's Project and Help menus: their items, and the ids HeaderBar.onMenuItem acts on. The
 * two menus' ids never clash, so one handler serves both.
 */
export class HeaderMenusUtils {
  static readonly SHOW_FOLDER_ITEM_ID = "show-folder";
  static readonly EXPORT_FOLDER_ITEM_ID = "export-folder";
  static readonly CLEAN_UP_ITEM_ID = "clean-up";
  static readonly UNUSED_AUDIO_ITEM_ID = "unused-audio";
  static readonly TIDY_UP_SAVES_ITEM_ID = "tidy-up-saves";
  static readonly DELETE_SAVES_ITEM_ID = "delete-saves";
  static readonly CLOSE_PROJECT_ITEM_ID = "close-project";
  static readonly DELETE_HISTORY_ITEM_ID = "delete-history";
  static readonly RECENT_PROBLEMS_ITEM_ID = "recent-problems";
  static readonly LOG_FOLDER_ITEM_ID = "log-folder";
  static readonly USER_GUIDE_ITEM_ID = "user-guide";
  static readonly TOUR_ITEM_ID = "tour";
  static readonly LICENSE_ITEM_ID = "license";
  static readonly REPORT_PROBLEM_ITEM_ID = "report-problem";
  private static readonly VERSION_ITEM_ID = "version";

  /** Only while a project is open, after "Show in …" (projectItems). */
  private static readonly PROJECT_ITEMS: MenuItem[] = [
    {
      id: HeaderMenusUtils.EXPORT_FOLDER_ITEM_ID,
      ...Texts.current.header.exportFolder,
      icon: "file-audio",
    },
    {
      id: HeaderMenusUtils.CLEAN_UP_ITEM_ID,
      ...Texts.current.header.cleanUp,
      icon: "clean-up",
      hasDividerBefore: true,
    },
    {
      id: HeaderMenusUtils.UNUSED_AUDIO_ITEM_ID,
      ...Texts.current.header.unusedAudio,
      icon: "file-audio",
    },
    {
      id: HeaderMenusUtils.TIDY_UP_SAVES_ITEM_ID,
      ...Texts.current.header.tidyUpSaves,
      icon: "clock",
    },
    {
      id: HeaderMenusUtils.DELETE_SAVES_ITEM_ID,
      ...Texts.current.header.deleteSaves,
      icon: "delete",
    },
    {
      id: HeaderMenusUtils.CLOSE_PROJECT_ITEM_ID,
      ...Texts.current.header.closeProject,
      icon: "close-project",
      hasDividerBefore: true,
    },
    {
      id: HeaderMenusUtils.DELETE_HISTORY_ITEM_ID,
      ...Texts.current.header.deleteHistory,
      icon: "delete",
      isDangerous: true,
    },
  ];
  /** The Help menu, always there: help first, then what to do when something went wrong. */
  private static readonly HELP_ITEMS: MenuItem[] = [
    {
      id: HeaderMenusUtils.USER_GUIDE_ITEM_ID,
      ...Texts.current.header.userGuide,
      icon: "user-guide",
    },
    {
      id: HeaderMenusUtils.TOUR_ITEM_ID,
      ...Texts.current.tour.menuItem,
      icon: "zap",
    },
    {
      id: HeaderMenusUtils.LICENSE_ITEM_ID,
      ...Texts.current.header.licenseAndPrivacy,
      icon: "license",
    },
    {
      id: HeaderMenusUtils.RECENT_PROBLEMS_ITEM_ID,
      ...Texts.current.header.recentProblems,
      icon: "warning",
      hasDividerBefore: true,
    },
    {
      id: HeaderMenusUtils.LOG_FOLDER_ITEM_ID,
      ...Texts.current.header.logFolder,
      icon: "log-folder",
    },
    {
      id: HeaderMenusUtils.REPORT_PROBLEM_ITEM_ID,
      ...Texts.current.header.reportProblem,
      icon: "report-problem",
    },
  ];

  /** The Project menu: what you do with the open project, ending with closing and deleting.
   * Preferences, the same for every project, are in Settings instead. "Show in …" is named like
   * the system's own file manager, so it reads as the familiar action. */
  static projectItems(fileManagerName: string | undefined): MenuItem[] {
    const header = Texts.current.header;
    const showFolder: MenuItem = {
      id: HeaderMenusUtils.SHOW_FOLDER_ITEM_ID,
      ...header.showIn(fileManagerName ?? header.fileManagerFallbackName),
      icon: "folder-open",
    };
    return [showFolder, ...HeaderMenusUtils.PROJECT_ITEMS];
  }

  /** The Help menu, with the app's version as its last line: where people look for it. Recent
   * problems says how many there are, once there are some. */
  static helpItems(recentProblemCount: number, appInfo: AppInfo | null): MenuItem[] {
    const items = HeaderMenusUtils.HELP_ITEMS.map((item) =>
      item.id === HeaderMenusUtils.RECENT_PROBLEMS_ITEM_ID && recentProblemCount > 0
        ? { ...item, label: Texts.current.header.recentProblemsCount(recentProblemCount) }
        : item,
    );
    if (!appInfo) return items;
    const version: MenuItem = {
      id: HeaderMenusUtils.VERSION_ITEM_ID,
      label: Texts.current.header.appVersion(appInfo.name, appInfo.version),
      isDisabled: true,
      hasDividerBefore: true,
    };
    return [...items, version];
  }
}
