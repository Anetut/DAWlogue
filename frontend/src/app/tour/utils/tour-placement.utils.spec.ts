import { TourPlacementUtils } from "./tour-placement.utils";

const WINDOW = { width: 1200, height: 800 };

describe("TourPlacementUtils", () => {
  it("puts the bubble in the middle when a step points at nothing", () => {
    expect(TourPlacementUtils.place([], WINDOW).side).toBe("center");
  });

  it("puts it below the target when there is room, centred under it", () => {
    const place = TourPlacementUtils.place(
      [{ top: 10, left: 500, width: 200, height: 40 }],
      WINDOW,
    );
    expect(place).toEqual({ side: "below", left: 440, top: 64, bottom: null });
  });

  it("puts it above a target near the bottom, growing upward", () => {
    const place = TourPlacementUtils.place(
      [{ top: 700, left: 500, width: 200, height: 60 }],
      WINDOW,
    );
    expect(place).toMatchObject({ side: "above", top: null, bottom: 114 });
  });

  it("puts it beside a target as tall as the window, right when there is room", () => {
    const tall = { top: 0, left: 0, width: 700, height: 800 };
    expect(TourPlacementUtils.place([tall], WINDOW)).toMatchObject({ side: "right", left: 714 });
    const right = { top: 0, left: 800, width: 400, height: 800 };
    expect(TourPlacementUtils.place([right], WINDOW)).toMatchObject({ side: "left", left: 466 });
  });

  it("fits it beside a centred dialog with only a narrow margin left", () => {
    const settings = { top: 13, left: 348, width: 488, height: 715 }; // as lit in the window
    expect(TourPlacementUtils.place([settings], { width: 1184, height: 741 })).toMatchObject({
      side: "right",
      left: 850,
    });
  });

  it("keeps clear of every lit part: beside Settings, away from its button in the header", () => {
    const button = { top: 3, left: 1126, width: 48, height: 48 };
    const settings = { top: 13, left: 348, width: 488, height: 715 };
    const place = TourPlacementUtils.place([button, settings], { width: 1184, height: 741 });
    expect(place).toMatchObject({ side: "left", left: 14 });
  });

  it("puts it inside a target with no room around it, near its bottom", () => {
    const history = { top: 44, left: -6, width: 900, height: 740 };
    expect(TourPlacementUtils.place([history], WINDOW)).toMatchObject({
      side: "inside",
      top: null,
      bottom: 16 + 28,
    });
  });

  it("keeps it inside the window at the edges", () => {
    const nearRight = { top: 10, left: 1150, width: 40, height: 30 };
    expect(TourPlacementUtils.place([nearRight], WINDOW).left).toBe(1200 - 320 - 16);
    const nearLeft = { top: 10, left: 0, width: 40, height: 30 };
    expect(TourPlacementUtils.place([nearLeft], WINDOW).left).toBe(16);
  });
});
