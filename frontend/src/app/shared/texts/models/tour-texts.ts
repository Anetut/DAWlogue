import type { MenuItemTexts } from "./menu-item-texts";
import type { TourStepId } from "./tour-step-id";
import type { TourStepTexts } from "./tour-step-texts";

/** The tour: its offer on the start screen, the bubble's buttons, and what each step says. */
export interface TourTexts {
  /** On the start screen, until taken or turned down. */
  offerTitle: string;
  offerText: string;
  offerStart: string;
  offerNotNow: string;
  /** In the Help menu, always. */
  menuItem: MenuItemTexts;
  stepOf(number: number, total: number): string; // "3 of 14"
  back: string;
  next: string;
  finish: string;
  skip: string;
  /** The steps, by id (TourStepsUtils lists them in order). */
  steps: Record<TourStepId, TourStepTexts>;
}
