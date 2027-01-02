import type { TourStepId } from "../../shared/texts/models/tour-step-id";

/** One step of the tour: what it points at, and what it opens to show it. */
export interface TourStep {
  id: TourStepId; // also names its texts (Texts.current.tour.steps)
  /** The `data-tour` name of what it points at; null: no target, the bubble in the middle. */
  target: string | null;
  opensMenu: boolean; // the target is a menu button: its menu opens for the step
  opensDialog: boolean; // the target opens a dialog (Settings): it opens, and is what is lit
  /** The version to select first, by its label, so the details panel shows it. */
  showsVersion: string | null;
}
