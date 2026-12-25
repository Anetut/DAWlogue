import type { UnusedFilePayload } from "../../../backend/cleanup/models/unused-file-payload";
import type { UnusedAudioFolder } from "../models/unused-audio-folder";

/** Groups unused files by folder, and works out which ones are chosen. */
export class UnusedAudioUtils {
  /** In the order of the (sorted) files: "Samples/Processed/Consolidate", "Samples/Recorded"… */
  static byFolder(files: UnusedFilePayload[]): UnusedAudioFolder[] {
    const folders = new Map<string, UnusedAudioFolder>();
    for (const file of files) {
      const folder = UnusedAudioUtils.folderOf(file.path);
      const group = folders.get(folder) ?? { folder, files: [], sizeBytes: 0 };
      group.files.push(file);
      group.sizeBytes += file.sizeBytes;
      folders.set(folder, group);
    }
    return [...folders.values()];
  }

  static chosenFiles(files: UnusedFilePayload[], leftOutFolders: string[]): UnusedFilePayload[] {
    return files.filter((file) => !leftOutFolders.includes(UnusedAudioUtils.folderOf(file.path)));
  }

  static fileName(path: string): string {
    return path.slice(path.lastIndexOf("/") + 1);
  }

  private static folderOf(path: string): string {
    const slash = path.lastIndexOf("/");
    return slash === -1 ? "(project folder)" : path.slice(0, slash);
  }
}
