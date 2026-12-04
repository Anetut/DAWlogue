import { TestBed } from "@angular/core/testing";

import { WelcomeScreen } from "./welcome-screen";

describe("WelcomeScreen", () => {
  it("asks to open a project folder", async () => {
    const fixture = TestBed.createComponent(WelcomeScreen);
    const opened = vi.fn();
    fixture.componentInstance.openProject.subscribe(opened);
    await fixture.whenStable();
    const button = (fixture.nativeElement as HTMLElement).querySelector("button");
    expect(button?.textContent.trim()).toBe("Open project folder…");
    button?.click();
    expect(opened).toHaveBeenCalledOnce();
  });
});
