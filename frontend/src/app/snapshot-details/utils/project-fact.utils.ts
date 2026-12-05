import type { SnapshotPayload } from "../../backend/models/snapshot-payload";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { ProjectFact } from "../models/project-fact";

/** The facts the details panel lists about a version; unknown values are left out. */
export class ProjectFactUtils {
  static describe(snapshot: SnapshotPayload): ProjectFact[] {
    const facts: ProjectFact[] = [];
    if (snapshot.tempoBpm !== null) {
      facts.push({ term: "Tempo", value: `${snapshot.tempoBpm} BPM` });
    }
    if (snapshot.trackCount !== null) {
      facts.push({ term: "Tracks", value: String(snapshot.trackCount) });
    }
    const fileCount = FormatUtils.pluralize(snapshot.fileCount, "file");
    facts.push({
      term: "Files",
      value: `${fileCount}, ${FormatUtils.formatBytes(snapshot.totalSizeBytes)}`,
    });
    if (snapshot.mainSetPath) facts.push({ term: "Set", value: snapshot.mainSetPath });
    if (snapshot.externalSampleCount > 0) {
      const samples = FormatUtils.pluralize(snapshot.externalSampleCount, "sample");
      facts.push({ term: "Outside the project", value: `${samples}, not in the snapshot` });
    }
    if (snapshot.liveVersion) facts.push({ term: "Saved with", value: snapshot.liveVersion });
    return facts;
  }
}
