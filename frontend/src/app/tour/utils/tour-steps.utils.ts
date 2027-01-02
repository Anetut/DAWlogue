import type { TourStep } from "../models/tour-step";

/**
 * The tour's steps, in order: the song's history and a version's details first, then the header
 * from left to right, the menus and Settings opened to show what is in them. The targets carry
 * `data-tour` attributes in their templates.
 */
export class TourStepsUtils {
  private static readonly VERSION_SHOWN = "v1.0"; // the sample song's version with a preview

  static readonly STEPS: readonly TourStep[] = [
    TourStepsUtils.step("welcome", null),
    TourStepsUtils.step("history", "history"),
    TourStepsUtils.step("details", "details", { showsVersion: TourStepsUtils.VERSION_SHOWN }),
    TourStepsUtils.step("note", "note", { showsVersion: TourStepsUtils.VERSION_SHOWN }),
    TourStepsUtils.step("preview", "preview", { showsVersion: TourStepsUtils.VERSION_SHOWN }),
    TourStepsUtils.step("versionActions", "version-actions", {
      showsVersion: TourStepsUtils.VERSION_SHOWN,
    }),
    TourStepsUtils.step("saveVersion", "save-version"),
    TourStepsUtils.step("status", "status"),
    TourStepsUtils.step("openInDaw", "open-in-daw"),
    TourStepsUtils.step("projectSwitcher", "project-switcher", { opensMenu: true }),
    TourStepsUtils.step("projectMenu", "project-menu", { opensMenu: true }),
    TourStepsUtils.step("settings", "settings", { opensDialog: true }),
    TourStepsUtils.step("helpMenu", "help-menu", { opensMenu: true }),
    TourStepsUtils.step("done", null),
  ];

  private static step(
    id: TourStep["id"],
    target: string | null,
    options: Partial<Pick<TourStep, "opensMenu" | "opensDialog" | "showsVersion">> = {},
  ): TourStep {
    return { id, target, opensMenu: false, opensDialog: false, showsVersion: null, ...options };
  }
}
