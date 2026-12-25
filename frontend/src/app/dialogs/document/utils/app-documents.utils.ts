import eula from "../../../../../../EULA.md";
import privacyNotice from "../../../../../../PRIVACY.md";
import thirdPartyNotices from "../../../../../../THIRD_PARTY_NOTICES.md";
import userGuide from "../../../../../../docs/USER_GUIDE.md";
import type { AppDocument } from "../models/app-document";
import { Texts } from "../../../shared/texts/texts";

/**
 * The documents the Help menu shows. Each is a Markdown file in the repository, built into the app
 * (angular.json: "loader": { ".md": "text" }), so it is written in one place only.
 */
export class AppDocumentsUtils {
  static userGuide(): AppDocument {
    return {
      title: Texts.current.header.userGuide.label,
      markdownFiles: [userGuide],
      imageFolder: "docs/",
    };
  }

  static licenseAndPrivacy(): AppDocument {
    return {
      title: Texts.current.header.licenseAndPrivacy.label,
      markdownFiles: [eula, privacyNotice, thirdPartyNotices],
    };
  }
}
