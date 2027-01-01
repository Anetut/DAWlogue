import eula from "../../../../../../EULA.md";
import privacyNotice from "../../../../../../PRIVACY.md";
import thirdPartyNotices from "../../../../../../THIRD_PARTY_NOTICES.md";
import type { AppDocument } from "../models/app-document";
import { Texts } from "../../../shared/texts/texts";

/**
 * The documents the Help menu shows in a document dialog. Each is a Markdown file in the
 * repository, built into the app (angular.json: "loader": { ".md": "text" }), so it is written in
 * one place only. The user guide has a window of its own (dialogs/guide/).
 */
export class AppDocumentsUtils {
  static licenseAndPrivacy(): AppDocument {
    return {
      title: Texts.current.header.licenseAndPrivacy.label,
      markdownFiles: [eula, privacyNotice, thirdPartyNotices],
    };
  }
}
