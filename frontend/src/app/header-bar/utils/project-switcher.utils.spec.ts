import { TestPayloads } from "../../testing/test-payloads";
import { ProjectSwitcherUtils } from "./project-switcher.utils";

describe("ProjectSwitcherUtils", () => {
  it("lists the open project first, then the other recent projects, then opening a folder", () => {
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
        isDisabled: false,
        removeLabel: "Remove Beat from this list",
        hasDividerBefore: true,
      },
      {
        id: "D:/Old",
        label: "Old",
        detail: "Not found: D:/Old",
        isDisabled: true,
        removeLabel: "Remove Old from this list",
        hasDividerBefore: false,
      },
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: true },
    ]);
  });

  it("shows only the open project and opening a folder when nothing else is recent", () => {
    const items = ProjectSwitcherUtils.menuItems([
      TestPayloads.recentProject({ name: "Song", folder: "C:/Song", isOpen: true }),
    ]);
    expect(items.map((item) => item.id)).toEqual(["current-project", "open-folder"]);
    expect(items[1]?.hasDividerBefore).toBe(true);
  });

  it("offers only opening a folder when there is nothing else", () => {
    expect(ProjectSwitcherUtils.menuItems([])).toEqual([
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: false },
    ]);
  });
});
