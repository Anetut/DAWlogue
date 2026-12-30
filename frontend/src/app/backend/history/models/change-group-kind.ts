/**
 * What a group of changes is about. Mirrors ChangeGroupKind in redawnance/core/models/change_summary.py:
 * the song (tempo, locators), tracks added or removed, one changed track, samples and files, or
 * "general" for lines saved before groups existed.
 */
export type ChangeGroupKind = "song" | "tracks" | "track" | "files" | "general";
