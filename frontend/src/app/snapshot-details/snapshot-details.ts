import { NgTemplateOutlet } from "@angular/common";
import { ChangeDetectionStrategy, Component, computed, input, output, signal } from "@angular/core";

import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { SnapshotPayload } from "../backend/history/models/snapshot-payload";
import { GraphGeometryUtils } from "../history-tree/utils/graph-geometry.utils";
import { ChangeGroups } from "../shared/change-groups/change-groups";
import { Icon } from "../shared/icon/icon";
import { FormatUtils } from "../shared/utils/format.utils";
import { SnapshotNameUtils } from "../shared/utils/snapshot-name.utils";
import type { NoteEdit } from "./models/note-edit";
import { NoteEditor } from "./note-editor/note-editor";
import { PreviewPanel } from "./preview-panel/preview-panel";
import { ProjectFactUtils } from "./utils/project-fact.utils";
import { Texts } from "../shared/texts/texts";

/** Side panel describing the selected snapshot: what changed and what the project looked like. */
@Component({
  selector: "app-snapshot-details",
  imports: [ChangeGroups, Icon, NgTemplateOutlet, NoteEditor, PreviewPanel],
  templateUrl: "./snapshot-details.html",
  styleUrl: "./snapshot-details.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SnapshotDetails {
  readonly project = input.required<ProjectPayload>();
  readonly snapshot = input<SnapshotPayload | undefined>(undefined);
  readonly restore = output<string>();
  readonly openAsCopy = output<string>();
  readonly saveNote = output<NoteEdit>();
  readonly renameBranch = output<string>();
  readonly makeMainBranch = output<string>(); // the snapshot id: any version of the branch
  readonly undoUpdate = output<string>(); // the snapshot id
  readonly choosePreview = output<string>();
  readonly downloadPreview = output<string>();
  readonly removePreview = output<string>();
  readonly deleteVersion = output<string>();
  readonly nameSave = output<string>(); // a save, to name as a version
  readonly collapse = output(); // fold the panel to a strip

  protected readonly historyTexts = Texts.current.history;

  /** The version whose note is being edited; selecting another version ends the edit. */
  private readonly editingNoteOf = signal<string | null>(null);
  protected readonly isEditingNote = computed(
    () => this.editingNoteOf() !== null && this.editingNoteOf() === this.snapshot()?.id,
  );

  protected readonly name = computed(() => {
    const snapshot = this.snapshot();
    return snapshot ? SnapshotNameUtils.nameOf(snapshot) : "";
  });
  /** How the buttons call it: "Restore this save…", "Delete this version…". */
  protected readonly kind = computed(
    () => Texts.current.history.kindNoun[this.snapshot()?.kind ?? "version"],
  );
  protected readonly isHead = computed(
    () => this.snapshot()?.id === this.project().status.headSnapshotId,
  );
  /** Restoring the version you are on only makes sense when something changed since. */
  protected readonly canRestore = computed(
    () => !this.isHead() || this.project().status.isModified,
  );
  /** The branch's colour, as on its line and cards in the tree. */
  protected readonly laneColorClass = computed(() =>
    GraphGeometryUtils.laneColorClass(this.snapshot()?.lane ?? 0),
  );
  protected readonly branch = computed(() =>
    this.project().branches.find((branch) => branch.id === this.snapshot()?.branchId),
  );
  protected readonly updatedAt = computed(() => {
    const updatedAt = this.snapshot()?.updatedAt;
    return updatedAt ? FormatUtils.formatDateTime(updatedAt) : "";
  });
  protected readonly createdAt = computed(() => {
    const snapshot = this.snapshot();
    return snapshot ? FormatUtils.formatDateTime(snapshot.createdAt) : "";
  });
  protected readonly facts = computed(() => {
    const snapshot = this.snapshot();
    return snapshot ? ProjectFactUtils.describe(snapshot) : [];
  });

  protected editNote(snapshotId: string): void {
    this.editingNoteOf.set(snapshotId);
  }

  protected finishNote(snapshotId: string, note: string): void {
    this.editingNoteOf.set(null);
    this.saveNote.emit({ snapshotId, note });
  }

  protected cancelNote(): void {
    this.editingNoteOf.set(null);
  }
}
