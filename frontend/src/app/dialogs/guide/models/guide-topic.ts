import type { DocumentBlock } from "../../document/models/document-block";

/** One topic of the user guide: a ### heading and what follows it, up to the next heading. */
export interface GuideTopic {
  slug: string; // as GitHub names the heading's anchor: "changes-you-havent-saved-yet"
  title: string;
  group: string; // the ## heading it is under: "Getting started"
  blocks: DocumentBlock[];
  text: string; // its words without formatting, to search
}
