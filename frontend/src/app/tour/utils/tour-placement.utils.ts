import type { TourBubblePosition } from "../models/tour-bubble-position";
import type { TourRect } from "../models/tour-rect";

/**
 * Where the bubble goes beside what a step lights: below it when there is room, else above, else
 * to its right or left; around all the lit parts together first, then around each one, taking the
 * first place that covers none of them (Settings lights its button in the header and the dialog
 * apart). A target too big for any of those (the whole history) gets it inside, near its bottom,
 * away from its first rows. Always inside the window, with a margin.
 */
export class TourPlacementUtils {
  static readonly BUBBLE_WIDTH = 320;
  static readonly GAP = 14; // between the target and the bubble
  static readonly MARGIN = 16; // between the bubble and the window's edge
  private static readonly SIDE_MARGIN = 8; // beside a tall target (Settings): a little is enough
  private static readonly ROOM_NEEDED = 210; // about the bubble's height, with its buttons

  static place(holes: TourRect[], viewport: { width: number; height: number }): TourBubblePosition {
    if (holes.length === 0) return { side: "center", left: 0, top: null, bottom: null };
    const all = TourPlacementUtils.around(holes);
    const groups = holes.length > 1 ? [all, ...holes] : [all];
    for (const group of groups) {
      const clear = TourPlacementUtils.besides(group, viewport).find(
        (place) => !holes.some((hole) => TourPlacementUtils.overlaps(place, hole, viewport)),
      );
      if (clear) return clear;
    }
    return TourPlacementUtils.inside(all, viewport);
  }

  /** One box around every part: what "around them all" means. */
  static around(holes: TourRect[]): TourRect {
    const top = Math.min(...holes.map((hole) => hole.top));
    const left = Math.min(...holes.map((hole) => hole.left));
    const bottom = Math.max(...holes.map((hole) => hole.top + hole.height));
    const right = Math.max(...holes.map((hole) => hole.left + hole.width));
    return { top, left, width: right - left, height: bottom - top };
  }

  /** The places beside `target` that fit in the window, best first. */
  private static besides(
    target: TourRect,
    viewport: { width: number; height: number },
  ): TourBubblePosition[] {
    const {
      BUBBLE_WIDTH: width,
      GAP: gap,
      ROOM_NEEDED: room,
      SIDE_MARGIN: side,
    } = TourPlacementUtils;
    const places: TourBubblePosition[] = [];
    const centered = TourPlacementUtils.clampLeft(
      target.left + target.width / 2 - width / 2,
      viewport,
    );
    const bottomEdge = target.top + target.height;
    if (viewport.height - bottomEdge >= room + gap) {
      places.push({ side: "below", left: centered, top: bottomEdge + gap, bottom: null });
    }
    if (target.top >= room + gap) {
      const bottom = viewport.height - target.top + gap;
      places.push({ side: "above", left: centered, top: null, bottom });
    }
    const top = TourPlacementUtils.clampTop(target.top, viewport);
    const right = target.left + target.width + gap;
    if (viewport.width - right >= width + side) {
      places.push({ side: "right", left: right, top, bottom: null });
    }
    const left = target.left - gap - width;
    if (left >= side) places.push({ side: "left", left, top, bottom: null });
    return places;
  }

  private static inside(
    target: TourRect,
    viewport: { width: number; height: number },
  ): TourBubblePosition {
    const { BUBBLE_WIDTH: width, GAP: gap } = TourPlacementUtils;
    const left = TourPlacementUtils.clampLeft(target.left + target.width / 2 - width / 2, viewport);
    const bottom = Math.max(0, viewport.height - (target.top + target.height)) + 2 * gap;
    return { side: "inside", left, top: null, bottom };
  }

  /** Whether the bubble there (about ROOM_NEEDED high) would cover `hole`. */
  private static overlaps(
    place: TourBubblePosition,
    hole: TourRect,
    viewport: { height: number },
  ): boolean {
    const height = TourPlacementUtils.ROOM_NEEDED;
    const top = place.top ?? viewport.height - (place.bottom ?? 0) - height;
    return (
      place.left < hole.left + hole.width &&
      place.left + TourPlacementUtils.BUBBLE_WIDTH > hole.left &&
      top < hole.top + hole.height &&
      top + height > hole.top
    );
  }

  private static clampLeft(left: number, viewport: { width: number }): number {
    const most = viewport.width - TourPlacementUtils.BUBBLE_WIDTH - TourPlacementUtils.MARGIN;
    return Math.max(TourPlacementUtils.MARGIN, Math.min(left, most));
  }

  private static clampTop(top: number, viewport: { height: number }): number {
    const most = viewport.height - TourPlacementUtils.ROOM_NEEDED - TourPlacementUtils.MARGIN;
    return Math.max(TourPlacementUtils.MARGIN, Math.min(top, most));
  }
}
