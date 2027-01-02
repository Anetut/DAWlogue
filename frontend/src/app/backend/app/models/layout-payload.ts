/** How the window was arranged last time. Mirrors LayoutPayload in redawnance/api/payloads/app.py. */
export interface LayoutPayload {
  isDetailsPanelCollapsed: boolean;
  isTourOffered: boolean; // the start screen offers the tour, until taken or turned down
}
