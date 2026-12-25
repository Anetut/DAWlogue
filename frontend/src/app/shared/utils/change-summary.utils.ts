import type { ChangeGroupPayload } from "../../backend/history/models/change-group-payload";
import { Texts } from "../texts/texts";

/** Short forms of a change summary, for places with room for a line or two. */
export class ChangeSummaryUtils {
  /**
   * The changes as short headlines, most important first. Changed tracks become one headline,
   * "3 tracks changed", or for a single track its name and first change.
   */
  static headlines(groups: ChangeGroupPayload[]): string[] {
    const trackGroups = groups.filter((group) => group.kind === "track");
    const headlines: string[] = [];
    for (const group of groups) {
      if (group.kind !== "track") headlines.push(...group.lines);
      else if (group === trackGroups[0])
        headlines.push(ChangeSummaryUtils.tracksHeadline(trackGroups));
    }
    return headlines;
  }

  private static tracksHeadline(trackGroups: ChangeGroupPayload[]): string {
    const [onlyGroup] = trackGroups;
    if (trackGroups.length === 1 && onlyGroup) {
      return `${onlyGroup.title}: ${onlyGroup.lines[0] ?? Texts.current.details.trackChangedFallback}`;
    }
    return Texts.current.details.tracksChanged(trackGroups.length);
  }
}
