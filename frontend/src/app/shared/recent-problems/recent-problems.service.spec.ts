import { TestBed } from "@angular/core/testing";

import { RecentProblemsService } from "./recent-problems.service";

describe("RecentProblemsService", () => {
  it("keeps the problems newest first, with when they happened", () => {
    const problems = TestBed.inject(RecentProblemsService);
    problems.record("Could not save", new Date("2026-12-31T14:30:00Z"));
    problems.record("Could not open", new Date("2026-12-31T14:32:00Z"));
    expect(problems.problems().map((problem) => problem.message)).toEqual([
      "Could not open",
      "Could not save",
    ]);
    expect(problems.problems()[1]?.happenedAt).toBe("2026-12-31T14:30:00.000Z");
  });

  it("keeps only the last 20", () => {
    const problems = TestBed.inject(RecentProblemsService);
    for (let index = 1; index <= 25; index++) problems.record(`Problem ${index}`);
    expect(problems.problems()).toHaveLength(20);
    expect(problems.problems()[0]?.message).toBe("Problem 25");
    expect(problems.problems()[19]?.message).toBe("Problem 6");
  });
});
