import { TestBed } from "@angular/core/testing";

import type { MatchingVersionPayload } from "../../backend/history/models/matching-version-payload";
import { MatchingVersionHint } from "./matching-version-hint";

async function renderHint(match: MatchingVersionPayload): Promise<string> {
  const fixture = TestBed.createComponent(MatchingVersionHint);
  fixture.componentRef.setInput("match", match);
  await fixture.whenStable();
  return (fixture.nativeElement as HTMLElement).textContent.replace(/\s+/g, " ").trim();
}

describe("MatchingVersionHint", () => {
  it("says when every file is back to an earlier version", async () => {
    expect(await renderHint({ label: "v1.0", kind: "version", isExact: true })).toBe(
      "Back to v1.0: every file is identical to it. You can still save it as a new version.",
    );
  });

  it("says when only the music matches an earlier version, and what can't be compared", async () => {
    expect(await renderHint({ label: "v1.0", kind: "version", isExact: false })).toBe(
      "Matches v1.0 again: tempo, tracks, devices, notes, mixer, automation and samples are " +
        "the same. Settings inside plugins can't be compared. You can still save it as a new " +
        "version.",
    );
  });
});
