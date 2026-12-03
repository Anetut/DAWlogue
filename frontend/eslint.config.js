// ESLint finds likely bugs and unclear code; Prettier (run separately) owns all formatting.
// Type-aware rules use tsconfig.json, so they can see types (e.g. unhandled promises).

import eslint from "@eslint/js";
import prettierConfig from "eslint-config-prettier/flat";
import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";

export default defineConfig(
  { ignores: ["node_modules/", "../ableton_vcs/web/"] },
  eslint.configs.recommended,
  tseslint.configs.strictTypeChecked,
  tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      // Numbers in template strings (`${count} files`) are intentional and readable.
      "@typescript-eslint/restrict-template-expressions": ["error", { allowNumber: true }],
      // `() => dialog.close()` is a clear idiom; only flag confusing void use elsewhere.
      "@typescript-eslint/no-confusing-void-expression": ["error", { ignoreArrowShorthand: true }],
      eqeqeq: "error",
      "no-console": "warn",
    },
  },
  {
    // This config file is plain JavaScript without type information.
    files: ["eslint.config.js"],
    extends: [tseslint.configs.disableTypeChecked],
  },
  prettierConfig, // last: switches off every rule that would fight with Prettier
);
