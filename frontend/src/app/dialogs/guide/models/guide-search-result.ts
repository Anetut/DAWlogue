import type { GuideTopic } from "./guide-topic";

/** A topic that matches a search, with a line of its text around the first match (null when only
 * its title matches). */
export interface GuideSearchResult {
  topic: GuideTopic;
  snippet: string | null;
}
