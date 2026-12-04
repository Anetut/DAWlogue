// ESLint finds likely bugs and unclear code; Prettier (run separately) owns all formatting.
// TypeScript rules are type-aware (they see types, e.g. unhandled promises); angular-eslint adds
// Angular's own rules for components and checks the HTML templates, accessibility included.

import eslint from "@eslint/js";
import angular from "angular-eslint";
import prettierConfig from "eslint-config-prettier/flat";
import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";

export default defineConfig(
  { ignores: ["node_modules/", ".angular/", "../ableton_vcs/web/"] },
  {
    files: ["**/*.ts"],
    extends: [
      eslint.configs.recommended,
      tseslint.configs.strictTypeChecked,
      tseslint.configs.stylisticTypeChecked,
      angular.configs.tsRecommended,
    ],
    processor: angular.processInlineTemplates,
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      "@angular-eslint/component-selector": [
        "error",
        { type: "element", prefix: "app", style: "kebab-case" },
      ],
      "@angular-eslint/prefer-on-push-component-change-detection": "error",
      // Numbers in template strings (`${count} files`) are intentional and readable.
      "@typescript-eslint/restrict-template-expressions": ["error", { allowNumber: true }],
      // `() => dialog.close()` is a clear idiom; only flag confusing void use elsewhere.
      "@typescript-eslint/no-confusing-void-expression": ["error", { ignoreArrowShorthand: true }],
      // Angular classes may be decorator-only; *Utils classes hold only static methods.
      "@typescript-eslint/no-extraneous-class": [
        "error",
        { allowWithDecorator: true, allowStaticOnly: true },
      ],
      eqeqeq: "error",
      "no-console": ["warn", { allow: ["error"] }],
    },
  },
  {
    files: ["**/*.html"],
    extends: [angular.configs.templateRecommended, angular.configs.templateAccessibility],
  },
  {
    // This config file is plain JavaScript without type information.
    files: ["eslint.config.js"],
    extends: [tseslint.configs.disableTypeChecked],
  },
  prettierConfig, // last: switches off every rule that would fight with Prettier
);
