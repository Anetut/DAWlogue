/**
 * How compact the header is: the roomiest step at which nothing is cut off. Fixed widths can't
 * know that (it depends on the project name and the status), so the header measures itself.
 *
 * Steps, each giving up one small thing so the header never jumps: 0 every label in words;
 * 1 short notes; 2 no app name; 3 Open in Ableton as an icon; 4 the short status; 5 "Save";
 * 6 the status notes as icons; 7 the actions as icons (CSS in header-bar.scss, classes step-1
 * ... step-7, adding up).
 */
export class HeaderFitUtils {
  private static readonly STEP_CLASSES = [1, 2, 3, 4, 5, 6, 7].map((step) => `step-${step}`);
  static readonly MOST_COMPACT_STEP = HeaderFitUtils.STEP_CLASSES.length;
  // What must never be cut off with "…" before the next step is tried. The activity note may
  // shorten: it lasts a moment, and the buttons shouldn't jump while it shows.
  private static readonly KEPT_WHOLE =
    ".status-badge .truncated, .status-problem .truncated, .project-name";

  /** The first (roomiest) step at which `fits` holds; the most compact when none does. */
  static roomiestFittingStep(fits: (step: number) => boolean): number {
    for (let step = 0; step < HeaderFitUtils.MOST_COMPACT_STEP; step++) {
      if (fits(step)) return step;
    }
    return HeaderFitUtils.MOST_COMPACT_STEP;
  }

  /** Puts the step's classes on the header: step-1 ... step-N. */
  static applyStep(header: HTMLElement, step: number): void {
    HeaderFitUtils.STEP_CLASSES.forEach((className, index) =>
      header.classList.toggle(className, step > index),
    );
  }

  /** Whether the header, as laid out now, cuts something off or spills over. */
  static isCutOff(header: HTMLElement): boolean {
    if (header.scrollWidth > header.clientWidth + 1) return true;
    return [...header.querySelectorAll<HTMLElement>(HeaderFitUtils.KEPT_WHOLE)].some(
      (element) => element.offsetParent !== null && element.scrollWidth > element.clientWidth + 1,
    );
  }

  /** Measure step by step (before the browser paints, so nothing flickers) and keep the first
   * that fits. */
  static fit(header: HTMLElement): void {
    const step = HeaderFitUtils.roomiestFittingStep((candidate) => {
      HeaderFitUtils.applyStep(header, candidate);
      return !HeaderFitUtils.isCutOff(header);
    });
    HeaderFitUtils.applyStep(header, step);
  }
}
