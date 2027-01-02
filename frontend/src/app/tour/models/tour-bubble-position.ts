/** Where the tour's bubble goes, in pixels from the window's edges. */
export interface TourBubblePosition {
  side: "below" | "above" | "right" | "left" | "inside" | "center";
  left: number;
  top: number | null; // set for "below", "right" and "left"
  bottom: number | null; // set for "above" and "inside": the bubble grows upward
}
