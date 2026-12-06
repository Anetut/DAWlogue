import { TestBed } from "@angular/core/testing";

import { NoteEditor } from "./note-editor";

async function renderEditor(note: string) {
  const fixture = TestBed.createComponent(NoteEditor);
  fixture.componentRef.setInput("note", note);
  await fixture.whenStable();
  const page = fixture.nativeElement as HTMLElement;
  const textArea = page.querySelector("textarea");
  if (!textArea) throw new Error("note editor has no text box");
  return { editor: fixture.componentInstance, page, textArea };
}

describe("NoteEditor", () => {
  it("starts with the current note and saves the edited one", async () => {
    const { editor, page, textArea } = await renderEditor("first idea");
    expect(textArea.value).toBe("first idea");
    const saved = vi.fn();
    editor.save.subscribe(saved);
    textArea.value = "first idea, with a bridge";
    page.querySelector<HTMLButtonElement>(".save")?.click();
    expect(saved).toHaveBeenCalledWith("first idea, with a bridge");
  });

  it("saves on Ctrl+Enter and cancels on Escape", async () => {
    const { editor, textArea } = await renderEditor("");
    const saved = vi.fn();
    const cancelled = vi.fn();
    editor.save.subscribe(saved);
    editor.cancelled.subscribe(cancelled);
    textArea.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }));
    textArea.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    expect(saved).toHaveBeenCalledWith("");
    expect(cancelled).toHaveBeenCalledOnce();
  });

  it("saves on ⌘Return on a Mac", async () => {
    const { editor, textArea } = await renderEditor("");
    const saved = vi.fn();
    editor.save.subscribe(saved);
    textArea.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", metaKey: true }));
    expect(saved).toHaveBeenCalledOnce();
  });
});
