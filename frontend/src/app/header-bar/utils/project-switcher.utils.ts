import type { RecentProjectPayload } from "../../backend/models/recent-project-payload";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";

/** The project switcher's menu: the other recent projects, then "Open project folder…". */
export class ProjectSwitcherUtils {
  /** Not a folder path, so it never clashes with a recent project's id. */
  static readonly OPEN_FOLDER_ITEM_ID = "open-folder";

  static menuItems(recentProjects: RecentProjectPayload[]): MenuItem[] {
    const otherProjects = recentProjects
      .filter((project) => !project.isOpen)
      .map((project): MenuItem => ({
        id: project.folder,
        label: project.name,
        detail: project.isAvailable ? project.folder : `Not found: ${project.folder}`,
        isDisabled: !project.isAvailable,
        removeLabel: `Remove ${project.name} from this list`,
      }));
    return [
      ...otherProjects,
      {
        id: ProjectSwitcherUtils.OPEN_FOLDER_ITEM_ID,
        label: "Open project folder…",
        hasDividerBefore: otherProjects.length > 0,
      },
    ];
  }
}
