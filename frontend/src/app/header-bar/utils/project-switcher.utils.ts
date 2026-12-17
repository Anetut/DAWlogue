import type { RecentProjectPayload } from "../../backend/models/recent-project-payload";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";

/**
 * The project switcher's menu: the open project (checked, with its folder, so you can see which
 * one this is), the other recent projects, then "Open project folder…".
 */
export class ProjectSwitcherUtils {
  /** Not folder paths, so they never clash with a recent project's id. */
  static readonly CURRENT_PROJECT_ITEM_ID = "current-project";
  static readonly OPEN_FOLDER_ITEM_ID = "open-folder";

  static menuItems(recentProjects: RecentProjectPayload[]): MenuItem[] {
    const currentProject = recentProjects.find((project) => project.isOpen);
    const otherProjects = recentProjects
      .filter((project) => !project.isOpen)
      .map((project, index): MenuItem => ({
        id: project.folder,
        label: project.name,
        detail: project.isAvailable ? project.folder : `Not found: ${project.folder}`,
        isDisabled: !project.isAvailable,
        removeLabel: `Remove ${project.name} from this list`,
        hasDividerBefore: index === 0 && currentProject !== undefined,
      }));
    return [
      ...(currentProject ? [ProjectSwitcherUtils.currentItem(currentProject)] : []),
      ...otherProjects,
      {
        id: ProjectSwitcherUtils.OPEN_FOLDER_ITEM_ID,
        label: "Open project folder…",
        hasDividerBefore: currentProject !== undefined || otherProjects.length > 0,
      },
    ];
  }

  /** The open project can't be taken off the list: it is the one in use. */
  private static currentItem(project: RecentProjectPayload): MenuItem {
    return {
      id: ProjectSwitcherUtils.CURRENT_PROJECT_ITEM_ID,
      label: project.name,
      detail: project.folder,
      isCurrent: true,
    };
  }
}
