import eula from "../../../../../../EULA.md";
import privacyNotice from "../../../../../../PRIVACY.md";
import thirdPartyNotices from "../../../../../../THIRD_PARTY_NOTICES.md";
import userGuide from "../../../../../../docs/USER_GUIDE.md";
import type { AppDocument } from "../models/app-document";

/**
 * The documents the Help menu shows. Each is a Markdown file in the repository, built into the app
 * (angular.json: "loader": { ".md": "text" }), so it is written in one place only.
 */
export class AppDocumentsUtils {
  static userGuide(): AppDocument {
    return { title: "How to use DAWlogue", markdownFiles: [userGuide] };
  }

  static licenseAndPrivacy(): AppDocument {
    return {
      title: "License and privacy",
      markdownFiles: [eula, privacyNotice, thirdPartyNotices],
    };
  }
}
