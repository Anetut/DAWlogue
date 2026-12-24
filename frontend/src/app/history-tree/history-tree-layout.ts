/**
 * The history tree's measurements that more than one part of it relies on: the rows
 * (HistoryRowsUtils), the graph drawn beside them (GraphGeometryUtils) and the component. A size
 * only one of them uses stays private there. Lengths are CSS pixels.
 */
export class HistoryTreeLayout {
  // Row heights. The graph's dots sit in the middle of their row, so both read these.
  static readonly VERSION_ROW_HEIGHT_PX = 68;
  static readonly SAVE_ROW_HEIGHT_PX = 40; // a save on its own row: one slim line
  static readonly SAVE_GROUP_ROW_HEIGHT_PX = 56; // "12 saves since v1.2", closed
  static readonly SAVE_GROUP_HEADING_HEIGHT_PX = 30; // above the saves of an opened run

  /** Around a dot, the area that counts as pointing at it: dots are small to hit. */
  static readonly HIT_RADIUS_PX = 12;

  /** How many branch colours there are: as many as $lane-colors in styles/_lane-colors.scss. */
  static readonly LANE_COLOR_COUNT = 6;
}
