import { TestPayloads } from "../../testing/test-payloads";
import { ProjectSwitcherUtils } from "./project-switcher.utils";

describe("ProjectSwitcherUtils", () => {
  it("lists the open project, the other recent ones, then opening and finding projects", () => {
    const items = ProjectSwitcherUtils.menuItems([
      TestPayloads.recentProject({ name: "Song", folder: "C:/Song", isOpen: true }),
      TestPayloads.recentProject({ name: "Beat", folder: "C:/Beat" }),
      TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
    ]);
    expect(items).toEqual([
      { id: "current-project", label: "Song", detail: "C:/Song", isCurrent: true },
      {
        id: "C:/Beat",
        label: "Beat",
        detail: "C:/Beat",
        isMuted: false,
        removeLabel: "Remove Beat from this list",
        hasDividerBefore: true,
      },
      {
        id: "D:/Old",
        label: "Old",
        detail: "Not found: D:/Old",
        isMuted: true, // greyed out, but picking it asks what to do
        removeLabel: "Remove Old from this list",
        hasDividerBefore: false,
      },
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: true },
      { id: "find-projects", label: "Find projects on this computer…" },
    ]);
  });

  it("shows only the open project and opening a folder when nothing else is recent", () => {
    const items = ProjectSwitcherUtils.menuItems([
      TestPayloads.recentProject({ name: "Song", folder: "C:/Song", isOpen: true }),
    ]);
    expect(items.map((item) => item.id)).toEqual([
      "current-project",
      "open-folder",
      "find-projects",
    ]);
    expect(items[1]?.hasDividerBefore).toBe(true);
  });

  it("offers only opening and finding projects when there is nothing else", () => {
    expect(ProjectSwitcherUtils.menuItems([])).toEqual([
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: false },
      { id: "find-projects", label: "Find projects on this computer…" },
    ]);
  });
});
