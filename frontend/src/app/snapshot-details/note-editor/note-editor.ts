import {
  ChangeDetectionStrategy,
  Component,
  type ElementRef,
  afterNextRender,
  input,
  output,
  viewChild,
} from "@angular/core";

/** Edit a version's note in place: Save (or Ctrl+Enter) and Cancel (or Escape). */
@Component({
  selector: "app-note-editor",
  templateUrl: "./note-editor.html",
  styleUrl: "./note-editor.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class NoteEditor {
  readonly note = input.required<string>();
  readonly save = output<string>();
  readonly cancelled = output();

  private readonly textArea = viewChild.required<ElementRef<HTMLTextAreaElement>>("noteInput");

  constructor() {
    afterNextRender(() => {
      const textArea = this.textArea().nativeElement;
      textArea.focus();
      textArea.setSelectionRange(textArea.value.length, textArea.value.length);
    });
  }

  protected saveNote(): void {
    this.save.emit(this.textArea().nativeElement.value);
  }

  protected onKeydown(event: KeyboardEvent): void {
    if (event.key === "Escape") {
      event.preventDefault();
      this.cancelled.emit();
    } else if (event.key === "Enter" && event.ctrlKey) {
      event.preventDefault();
      this.saveNote();
    }
  }
}
