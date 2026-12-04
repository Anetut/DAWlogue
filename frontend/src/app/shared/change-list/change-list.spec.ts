import { TestBed } from "@angular/core/testing";

import { ChangeList } from "./change-list";

describe("ChangeList", () => {
  it("shows the heading and every line", async () => {
    const fixture = TestBed.createComponent(ChangeList);
    fixture.componentRef.setInput("heading", "Changes since v1.0");
    fixture.componentRef.setInput("lines", ["Tempo 120 → 124 BPM", "Files: 1 modified"]);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".field__label")?.textContent).toBe("Changes since v1.0");
    const lines = [...page.querySelectorAll("li")].map((item) => item.textContent);
    expect(lines).toEqual(["Tempo 120 → 124 BPM", "Files: 1 modified"]);
  });
});
