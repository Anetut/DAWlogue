import type { GuideTopic } from "./guide-topic";

/** A ## group of the user guide, like "Getting started", with its topics in order. */
export interface GuideGroup {
  title: string;
  topics: GuideTopic[];
}
