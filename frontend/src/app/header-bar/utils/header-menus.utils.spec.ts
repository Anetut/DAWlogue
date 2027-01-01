import { HeaderMenusUtils } from "./header-menus.utils";

describe("HeaderMenusUtils", () => {
  it("starts the Project menu with showing the folder, named like the file manager", () => {
    const [first, ...rest] = HeaderMenusUtils.projectItems("Explorer");
    expect(first).toMatchObject({
      id: HeaderMenusUtils.SHOW_FOLDER_ITEM_ID,
      label: "Show in Explorer",
    });
    expect(rest.at(-1)).toMatchObject({
      id: HeaderMenusUtils.DELETE_HISTORY_ITEM_ID,
      isDangerous: true,
    });
  });

  it("names the file manager in general when the system's isn't known", () => {
    expect(HeaderMenusUtils.projectItems(undefined)[0]?.label).toBe("Show in file manager");
  });

  it("counts the recent problems in the Help menu once there are some", () => {
    const labelOf = (count: number) =>
      HeaderMenusUtils.helpItems(count, null).find(
        (item) => item.id === HeaderMenusUtils.RECENT_PROBLEMS_ITEM_ID,
      )?.label;
    expect(labelOf(0)).toBe("Recent problems");
    expect(labelOf(2)).toBe("Recent problems (2)");
  });

  it("ends the Help menu with the app's version, which can't be chosen", () => {
    const items = HeaderMenusUtils.helpItems(0, {
      name: "ReDAWnance",
      version: "1.2.3",
      fileManagerName: "Explorer",
    });
    expect(items.at(-1)).toMatchObject({ label: "ReDAWnance 1.2.3", isDisabled: true });
  });
});
