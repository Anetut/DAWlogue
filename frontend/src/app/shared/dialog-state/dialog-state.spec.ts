import { DialogState } from "./dialog-state";

describe("DialogState", () => {
  it("is closed until opened, and closed again after close", () => {
    const dialog = new DialogState<{ label: string }>();
    expect(dialog.isOpen).toBe(false);
    dialog.open({ label: "v1.0" });
    expect(dialog.state()).toEqual({ label: "v1.0" });
    dialog.close();
    expect(dialog.state()).toBeNull();
  });

  it("updates some fields of the open dialog", () => {
    const dialog = new DialogState<{ label: string; isBusy: boolean }>();
    dialog.open({ label: "v1.0", isBusy: false });
    dialog.update({ isBusy: true });
    expect(dialog.state()).toEqual({ label: "v1.0", isBusy: true });
  });

  it("ignores updates while closed", () => {
    const dialog = new DialogState<{ isBusy: boolean }>();
    dialog.update({ isBusy: true });
    expect(dialog.state()).toBeNull();
  });
});
