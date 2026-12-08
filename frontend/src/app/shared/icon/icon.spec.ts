import { TestBed } from "@angular/core/testing";

import { Icon } from "./icon";

describe("Icon", () => {
  it("draws the named SVG from the icons folder, hidden from screen readers", async () => {
    const fixture = TestBed.createComponent(Icon);
    fixture.componentRef.setInput("name", "warning");
    await fixture.whenStable();
    const host = fixture.nativeElement as HTMLElement;
    expect(host.style.getPropertyValue("--icon-url")).toBe('url("icons/warning.svg")');
    expect(host.getAttribute("aria-hidden")).toBe("true");
    expect(host.dataset["icon"]).toBe("warning");
  });
});
