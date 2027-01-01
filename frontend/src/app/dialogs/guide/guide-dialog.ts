import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  effect,
  input,
  output,
  viewChild,
} from "@angular/core";

import { Icon } from "../../shared/icon/icon";
import { ModalDialog } from "../../shared/modal-dialog/modal-dialog";
import { Texts } from "../../shared/texts/texts";
import { DocumentContent } from "../document/document-content/document-content";
import type { GuideGroup } from "./models/guide-group";
import type { GuideSearchResult } from "./models/guide-search-result";
import type { GuideTopic } from "./models/guide-topic";

/**
 * The user guide, one topic at a time: the topics grouped on the left (a picker in a narrow
 * window), a search box above them, the topic on the right with Previous and Next.
 */
@Component({
  selector: "app-guide-dialog",
  imports: [DocumentContent, Icon, ModalDialog],
  templateUrl: "./guide-dialog.html",
  styleUrl: "./guide-dialog.scss",
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class GuideDialog {
  readonly title = input.required<string>();
  readonly groups = input.required<GuideGroup[]>();
  readonly topic = input.required<GuideTopic | null>();
  readonly query = input.required<string>();
  readonly results = input.required<GuideSearchResult[]>();
  readonly previous = input.required<GuideTopic | null>();
  readonly next = input.required<GuideTopic | null>();
  readonly showTopic = output<string>();
  readonly searchChanged = output<string>();
  readonly closed = output();

  protected readonly texts = Texts.current.guide;
  private readonly reading = viewChild<ElementRef<HTMLElement>>("reading");

  constructor() {
    // A new topic starts at its top, not where the one before was scrolled to.
    effect(() => {
      this.topic();
      const reading = this.reading()?.nativeElement;
      if (reading) reading.scrollTop = 0;
    });
  }

  protected onSearchInput(event: Event): void {
    this.searchChanged.emit((event.target as HTMLInputElement).value);
  }

  protected onPick(event: Event): void {
    this.showTopic.emit((event.target as HTMLSelectElement).value);
  }
}
