import { HeaderFitUtils } from "./header-fit.utils";

describe("HeaderFitUtils", () => {
  it("keeps the roomiest step that fits", () => {
    expect(HeaderFitUtils.roomiestFittingStep((step) => step >= 2)).toBe(2);
    expect(HeaderFitUtils.roomiestFittingStep(() => true)).toBe(0);
  });

  it("falls back to icons only when nothing fits", () => {
    expect(HeaderFitUtils.roomiestFittingStep(() => false)).toBe(HeaderFitUtils.MOST_COMPACT_STEP);
  });

  it("puts each step's classes on the header, adding up", () => {
    const header = document.createElement("div");
    HeaderFitUtils.applyStep(header, 2);
    expect([...header.classList]).toEqual(["step-1", "step-2"]);
    HeaderFitUtils.applyStep(header, 0);
    expect([...header.classList]).toEqual([]);
    HeaderFitUtils.applyStep(header, HeaderFitUtils.MOST_COMPACT_STEP);
    expect(header.classList).toHaveLength(7);
  });
});
