/**
 * attached: attached by itself (the DAW had nothing unsaved). The others ask first: the set had
 * unsaved changes, the DAW's set could not be told, or the version has audio already.
 */
export type ExportNoticeKind = "attached" | "askUnsaved" | "askUnknown" | "askReplace";
