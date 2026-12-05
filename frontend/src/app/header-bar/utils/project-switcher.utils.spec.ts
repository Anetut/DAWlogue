import { TestPayloads } from "../../testing/test-payloads";
import { ProjectSwitcherUtils } from "./project-switcher.utils";

describe("ProjectSwitcherUtils", () => {
  it("lists the other recent projects, then opening a folder", () => {
    const items = ProjectSwitcherUtils.menuItems([
      TestPayloads.recentProject({ name: "Song", folder: "C:/Song", isOpen: true }),
      TestPayloads.recentProject({ name: "Beat", folder: "C:/Beat" }),
      TestPayloads.recentProject({ name: "Old", folder: "D:/Old", isAvailable: false }),
    ]);
    expect(items).toEqual([
      {
        id: "C:/Beat",
        label: "Beat",
        detail: "C:/Beat",
        isDisabled: false,
        removeLabel: "Remove Beat from this list",
      },
      {
        id: "D:/Old",
        label: "Old",
        detail: "Not found: D:/Old",
        isDisabled: true,
        removeLabel: "Remove Old from this list",
      },
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: true },
    ]);
  });

  it("offers only opening a folder when there is nothing else", () => {
    expect(ProjectSwitcherUtils.menuItems([])).toEqual([
      { id: "open-folder", label: "Open project folder…", hasDividerBefore: false },
    ]);
  });
});
