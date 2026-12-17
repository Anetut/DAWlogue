import { ChangeDetectionStrategy, Component, signal } from "@angular/core";
import { TestBed } from "@angular/core/testing";

import { ModalDialog } from "./modal-dialog";

/** A parent that puts content into the dialog, the way real dialogs use it. */
@Component({
  imports: [ModalDialog],
  template: `
    <app-modal-dialog
      title="Restore v1.0?"
      confirmLabel="Restore"
      [isBusy]="isBusy()"
      busyLabel="Restoring…"
      [busyMessage]="busyMessage()"
      [errorMessage]="errorMessage()"
      (confirmed)="confirmed = confirmed + 1"
      (cancelled)="cancelled = cancelled + 1"
    >
      <p class="content">The working project will be replaced.</p>
    </app-modal-dialog>
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
class DialogHost {
  readonly isBusy = signal(false);
  readonly busyMessage = signal<string | null>(null);
  readonly errorMessage = signal<string | null>(null);
  confirmed = 0;
  cancelled = 0;
}

@Component({
  imports: [ModalDialog],
  template: `
    <app-modal-dialog
      title="Delete?"
      confirmLabel="Delete"
      [isConfirmDisabled]="true"
      (confirmed)="confirmed = confirmed + 1"
    />
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
class ConfirmDisabledHost {
  confirmed = 0;
}

async function renderDialog(): Promise<{ host: DialogHost; page: HTMLElement }> {
  const fixture = TestBed.createComponent(DialogHost);
  await fixture.whenStable();
  return { host: fixture.componentInstance, page: fixture.nativeElement as HTMLElement };
}

describe("ModalDialog", () => {
  it("opens with its title and the caller's content", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector("dialog")?.hasAttribute("open")).toBe(true);
    expect(page.querySelector(".title")?.textContent).toBe("Restore v1.0?");
    expect(page.querySelector(".content")?.textContent).toBe(
      "The working project will be replaced.",
    );
  });

  it("confirms on submit and cancels on the cancel button or Escape", async () => {
    const { host, page } = await renderDialog();
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    page.querySelector<HTMLButtonElement>("button[type=button]")?.click();
    page.querySelector("dialog")?.dispatchEvent(new Event("cancel", { cancelable: true }));
    expect([host.confirmed, host.cancelled]).toEqual([1, 2]);
  });

  it("blocks both buttons while busy and shows an error", async () => {
    const fixture = TestBed.createComponent(DialogHost);
    fixture.componentInstance.isBusy.set(true);
    fixture.componentInstance.errorMessage.set("A version named v1.0 already exists.");
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const buttons = [...page.querySelectorAll("button")];
    expect(buttons.every((button) => button.disabled)).toBe(true);
    expect(page.querySelector(".error")?.textContent).toBe("A version named v1.0 already exists.");
  });

  it("shows that the action is running: a spinner, the busy label and why it takes long", async () => {
    const fixture = TestBed.createComponent(DialogHost);
    fixture.componentInstance.isBusy.set(true);
    fixture.componentInstance.busyMessage.set("This can take a minute.");
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    const confirmButton = page.querySelector("button[type=submit]");
    expect(confirmButton?.querySelector(".button__spinner")).not.toBeNull();
    expect(confirmButton?.textContent.trim()).toBe("Restoring…");
    expect(page.querySelector(".busy-message")?.textContent).toBe("This can take a minute.");
    expect(page.querySelector("form")?.getAttribute("aria-busy")).toBe("true");
  });

  it("does not confirm while confirming is disabled", async () => {
    const fixture = TestBed.createComponent(ConfirmDisabledHost);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector<HTMLButtonElement>("button[type=submit]")?.disabled).toBe(true);
    page.querySelector("form")?.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(fixture.componentInstance.confirmed).toBe(0);
  });

  it("shows neither spinner nor busy message while idle", async () => {
    const { page } = await renderDialog();
    expect(page.querySelector(".button__spinner")).toBeNull();
    expect(page.querySelector(".busy-message")).toBeNull();
    expect(page.querySelector("button[type=submit]")?.textContent.trim()).toBe("Restore");
  });
});
