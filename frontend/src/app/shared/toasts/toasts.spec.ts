import { TestBed } from "@angular/core/testing";

import { ToastService } from "./toast.service";
import { Toasts } from "./toasts";

describe("Toasts", () => {
  async function render(): Promise<{ page: HTMLElement; toasts: ToastService }> {
    const fixture = TestBed.createComponent(Toasts);
    await fixture.whenStable();
    return { page: fixture.nativeElement as HTMLElement, toasts: TestBed.inject(ToastService) };
  }

  it("closes a plain toast with a click anywhere on it", async () => {
    const { page, toasts } = await render();
    toasts.show("Saved v1.1", "success");
    TestBed.tick();
    page.querySelector<HTMLButtonElement>("button.toast")?.click();
    expect(toasts.toasts()).toEqual([]);
  });

  it("shows a toast's buttons, the first one as the main one, and a close button", async () => {
    const { page, toasts } = await render();
    const attach = vi.fn();
    toasts.show("Attach it?", "info", {
      actions: [
        { label: "Attach", run: attach },
        { label: "Ignore", run: vi.fn() },
      ],
      staysOpen: true,
    });
    TestBed.tick();
    const buttons = [...page.querySelectorAll<HTMLButtonElement>(".toast-action")];
    expect(buttons.map((button) => button.textContent.trim())).toEqual(["Attach", "Ignore"]);
    expect(buttons[0]?.classList).toContain("toast-action--main");
    expect(page.querySelector(".toast-dismiss")?.getAttribute("aria-label")).toBe("Close");
    page.querySelector<HTMLElement>(".toast--with-actions")?.click(); // not a button itself
    expect(toasts.toasts()).toHaveLength(1);
    buttons[0]?.click();
    expect(attach).toHaveBeenCalledOnce();
    expect(toasts.toasts()).toEqual([]);
  });
});
