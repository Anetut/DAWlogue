import type { RecentProjectPayload } from "../../backend/project/models/recent-project-payload";
import type { MenuItem } from "../../shared/menu-button/models/menu-item";
import { Texts } from "../../shared/texts/texts";

/**
 * The project switcher's menu: the open project (checked, with its folder, so you can see which
 * one this is), the other recent projects, then "Open project folder…" and "Find projects…".
 */
export class ProjectSwitcherUtils {
  /** Not folder paths, so they never clash with a recent project's id. */
  static readonly CURRENT_PROJECT_ITEM_ID = "current-project";
  static readonly OPEN_FOLDER_ITEM_ID = "open-folder";
  static readonly FIND_PROJECTS_ITEM_ID = "find-projects";

  static menuItems(recentProjects: RecentProjectPayload[]): MenuItem[] {
    const currentProject = recentProjects.find((project) => project.isOpen);
    const otherProjects = recentProjects
      .filter((project) => !project.isOpen)
      .map((project, index): MenuItem => ({
        id: project.folder,
        label: project.name,
        detail: project.isAvailable
          ? project.folder
          : Texts.current.project.notFound(project.folder),
        isMuted: !project.isAvailable, // greyed out, but picking it asks what to do
        removeLabel: Texts.current.project.removeFromList(project.name),
        hasDividerBefore: index === 0 && currentProject !== undefined,
      }));
    return [
      ...(currentProject ? [ProjectSwitcherUtils.currentItem(currentProject)] : []),
      ...otherProjects,
      {
        id: ProjectSwitcherUtils.OPEN_FOLDER_ITEM_ID,
        label: Texts.current.project.openProjectFolder,
        hasDividerBefore: currentProject !== undefined || otherProjects.length > 0,
      },
      { id: ProjectSwitcherUtils.FIND_PROJECTS_ITEM_ID, label: Texts.current.findProjects.link },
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
