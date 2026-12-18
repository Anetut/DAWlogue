import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../../testing/test-payloads";
import { ChangeGroups } from "./change-groups";

describe("ChangeGroups", () => {
  it("shows each group's title once, with its changes below", async () => {
    const fixture = TestBed.createComponent(ChangeGroups);
    fixture.componentRef.setInput("groups", [
      TestPayloads.changeGroup("song", "Song", ["Tempo 120 → 124 BPM"]),
      TestPayloads.changeGroup("track", "Bass", ["Added EQ Eight", "Volume 0.0 → -3.0 dB"]),
    ]);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const groups = [...page.querySelectorAll(".group")].map((group) => ({
      title: group.querySelector(".group-title")?.textContent,
      lines: [...group.querySelectorAll("li")].map((line) => line.textContent),
    }));
    expect(groups).toEqual([
      { title: "Song", lines: ["Tempo 120 → 124 BPM"] },
      { title: "Bass", lines: ["Added EQ Eight", "Volume 0.0 → -3.0 dB"] },
    ]);
    expect(page.querySelectorAll(".group--track")).toHaveLength(1);
  });

  it("shows lines saved before groups existed without a heading", async () => {
    const fixture = TestBed.createComponent(ChangeGroups);
    fixture.componentRef.setInput("groups", [
      TestPayloads.changeGroup("general", "", ["Old line"]),
    ]);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector(".group-title")).toBeNull();
    expect(page.querySelector("li")?.textContent).toBe("Old line");
  });
});
