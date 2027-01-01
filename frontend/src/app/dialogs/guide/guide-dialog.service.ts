import { Injectable, computed, signal } from "@angular/core";

import userGuide from "../../../../../docs/USER_GUIDE.md";
import type { GuideGroup } from "./models/guide-group";
import type { GuideSearchResult } from "./models/guide-search-result";
import type { GuideTopic } from "./models/guide-topic";
import { GuideUtils } from "./utils/guide.utils";

/**
 * The user guide's window (Help › How to use …): one topic at a time, picked from the list or
 * found with search. The guide is docs/USER_GUIDE.md, built into the app; its pictures are served
 * from docs/ (scripts/copy-doc-images.mjs). It opens on the topic read last, or the first one.
 */
@Injectable({ providedIn: "root" })
export class GuideDialogService {
  private static readonly IMAGE_FOLDER = "docs/";

  private readonly openState = signal(false);
  private readonly topicSlug = signal<string | null>(null);
  private readonly queryState = signal("");

  readonly isOpen = this.openState.asReadonly();
  readonly query = this.queryState.asReadonly();
  readonly groups: GuideGroup[] = GuideUtils.groups(userGuide, GuideDialogService.IMAGE_FOLDER);
  private readonly topics: GuideTopic[] = this.groups.flatMap((group) => group.topics);

  readonly topic = computed(
    (): GuideTopic | null =>
      this.topics.find((topic) => topic.slug === this.topicSlug()) ?? this.topics[0] ?? null,
  );
  readonly results = computed((): GuideSearchResult[] =>
    GuideUtils.search(this.groups, this.queryState()),
  );
  readonly previous = computed(() => this.neighbour(-1));
  readonly next = computed(() => this.neighbour(1));

  open(): void {
    this.openState.set(true);
  }

  close(): void {
    this.openState.set(false);
    this.queryState.set("");
  }

  /** A topic by its slug, from the list, a search result, a link ("#settings") or Previous/Next.
   * An unknown one (a link to nowhere) changes nothing. */
  show(slug: string): void {
    const bare = slug.replace(/^#/, "");
    if (this.topics.some((topic) => topic.slug === bare)) this.topicSlug.set(bare);
  }

  search(query: string): void {
    this.queryState.set(query);
  }

  private neighbour(step: number): GuideTopic | null {
    const current = this.topic();
    const index = current ? this.topics.indexOf(current) : -1;
    return index < 0 ? null : (this.topics[index + step] ?? null);
  }
}
