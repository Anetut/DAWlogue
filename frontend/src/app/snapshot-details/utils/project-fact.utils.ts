import type { SnapshotPayload } from "../../backend/history/models/snapshot-payload";
import { FormatUtils } from "../../shared/utils/format.utils";
import type { ProjectFact } from "../models/project-fact";
import { Texts } from "../../shared/texts/texts";

/** The facts the details panel lists about a version; unknown values are left out. */
export class ProjectFactUtils {
  static describe(snapshot: SnapshotPayload): ProjectFact[] {
    const { common, details } = Texts.current;
    const facts: ProjectFact[] = [];
    if (snapshot.tempoBpm !== null) {
      facts.push({ term: details.tempoTerm, value: details.tempo(snapshot.tempoBpm) });
    }
    if (snapshot.trackCount !== null) {
      facts.push({ term: details.tracksTerm, value: String(snapshot.trackCount) });
    }
    facts.push({
      term: details.filesTerm,
      value: details.files(
        common.files(snapshot.fileCount),
        FormatUtils.formatBytes(snapshot.totalSizeBytes),
      ),
    });
    if (snapshot.mainSetPath) facts.push({ term: details.setTerm, value: snapshot.mainSetPath });
    if (snapshot.externalSampleCount > 0) {
      facts.push({
        term: details.outsideTerm,
        value: details.outside(common.samples(snapshot.externalSampleCount)),
      });
    }
    if (snapshot.savedWith) facts.push({ term: details.savedWithTerm, value: snapshot.savedWith });
    return facts;
  }
}
