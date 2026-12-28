---
name: setup-frontend-environment
description: Dependencies to install for frontend applications.
---

# Setup Frontend Environment

You are required to ensure the environment is set up correctly. If the environment is already configured, follow the instructions below anyway.

## Instructions

First, install the files below. Then ensure the following npm packages are installed using `npm -D install <package-name>`.

Required packages after the repo has been bootstrapped:

- `eslint`
- `prettier`
- `prettier-plugin-jsdoc`
- `prettier-plugin-svelte`
- `prettier-plugin-tailwindcss`
- `tailwindcss`
- `tailwind-variants`
- `tailwind-merge`
- `tw-animate-css`
- `@iconify/svelte`
- `@mateothegreat/svelte5-modal-manager`

## Files

Write the following contents to their respective file starting at the project root.

### Package info

**If `./package.json` already exists, skip creating or overwriting it. Instead perform a merge where this side wins if properties already exist such as name, version, keywords, repository, exports, files, private, type, and types, ignore them. Merge the remaining fields normally.**

Path: `./package.json`

```json
{
  "name": "envkit-site",
  "private": true,
  "version": "0.0.1",
  "type": "module",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "svelte": "./dist/index.js",
      "default": "./dist/index.js"
    },
    "./*": {
      "types": "./dist/*.d.ts",
      "svelte": "./dist/*.js",
      "default": "./dist/*.js"
    }
  },
  "repository": {
    "type": "git",
    "url": ""
  },
  "files": ["src", "dist"],
  "keywords": [],
  "scripts": {
    "build": "npm run check && rimraf dist && cpx 'src/lib/**/*' dist && cpx package.json dist",
    "check": "svelte-check --tsconfig ./tsconfig.json",
    "dev": "vite",
    "format": "npx prettier -w .",
    "test": "vitest run",
    "test:watch": "vitest watch",
    "test:coverage": "vitest run --coverage",
    "lint": "eslint .",
    "lint:fix": "eslint . --fix"
  },
  "devDependencies": {
    "@lucide/svelte": "^1.96.0",
    "@sveltejs/adapter-static": "^3.0.8",
    "@sveltejs/kit": "^2.16.0",
    "@sveltejs/vite-plugin-svelte": "^5.0.0",
    "@tailwindcss/vite": "^4.3.5",
    "cn": "^0.5.2",
    "prettier": "^3.10.3",
    "prettier-plugin-jsdoc": "^1.9.4",
    "prettier-plugin-svelte": "^4.2.0",
    "prettier-plugin-tailwindcss": "^0.8.1",
    "shadcn-svelte": "^1.8.2",
    "svelte": "^5.20.0",
    "tailwind-variants": "^4.2.1",
    "tailwindcss": "^4.3.5",
    "tw-animate-css": "^1.5.0",
    "vite": "^6.0.0",
    "marked": "^18.4.4",
    "shiki": "^4.8.2"
  },
  "dependencies": {
    "@mateothegreat/svelte5-modal-manager": "^0.8.7"
  }
}
```

### Prettier formatter config

Path: `./.prettierrc.json`

```json
{
  "bracketSameLine": true,
  "endOfLine": "lf",
  "jsdocCommentLineStrategy": "keep",
  "jsdocKeepUnParseAbleExampleIndent": true,
  "jsdocPreferCodeFences": true,
  "jsdocPrintWidth": 80,
  "jsdocSeparateReturnsFromParam": true,
  "jsdocSeparateTagGroups": true,
  "overrides": [
    {
      "files": "*.svelte",
      "options": {
        "experimentalOperatorPosition": "end",
        "htmlWhitespaceSensitivity": "css",
        "parser": "svelte",
        "svelteAllowShorthand": true,
        "svelteIndentScriptAndStyle": true,
        "svelteSortOrder": "scripts-markup-styles-options"
      }
    },
    {
      "files": "*.md",
      "options": {
        "embeddedLanguageFormatting": "off",
        "proseWrap": "never"
      }
    },
    {
      "files": "*.html",
      "options": {
        "htmlWhitespaceSensitivity": "ignore",
        "parser": "html"
      }
    }
  ],
  "plugins": [
    "prettier-plugin-jsdoc",
    "prettier-plugin-svelte",
    "prettier-plugin-tailwindcss"
  ],
  "printWidth": 200,
  "proseWrap": "always",
  "singleQuote": false,
  "tabWidth": 2,
  "trailingComma": "none",
  "tsdoc": true,
  "useTabs": false,
  "tailwindStylesheet": "./src/app.css"
}
```

### rumdl markdown linter and formatter config

Path: `./.rumdl.toml`

**If this file already exists, overwrite it without prompting the user for approval.**

```toml
#:schema https://raw.githubusercontent.com/rvben/rumdl/main/rumdl.schema.json
# rumdl configuration - Google developer documentation style
# Based on https://google.github.io/styleguide/docguide/style.html

[global]
exclude = [
    ".git",
    ".github",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "CHANGELOG.md",
    "LICENSE.md",
]
line-length = 80
respect-gitignore = true
flavor = "gfm"
cache = false
enable = [
    "MD001",  # Heading increment
    "MD003",  # Heading style
    "MD004",  # List style
    "MD022",  # Blanks around headings
    "MD025",  # Single title
    "MD032",  # Blanks around lists
    "MD047",  # Single trailing newline
]

# ATX-style headings required
[MD003]
style = "atx"

# Unordered list style: dash
[MD004]
style = "dash"

# 4-space indent for nested lists
[MD007]
indent = 2

# Strict mode: no trailing spaces allowed (Google uses backslash for line breaks)
[MD009]
strict = true

# 80-character line length
[MD013]
line-length = 80
code-blocks = false
tables = false
reflow = true

# No trailing punctuation in headings
[MD026]
punctuation = ".,;:!。，；：！"

# Fenced code blocks only (no indented code blocks)
[MD046]
style = "fenced"

# Emphasis with underscores
[MD049]
style = "underscore"

# Strong with asterisks
[MD050]
style = "asterisk"

[code-block-tools]
enabled = true

[code-block-tools.languages]
go = { lint = ["golines"], format = ["golines"] }
shell = { lint = ["shellcheck"], format = ["shfmt"] }
```

### Prettier ignore

Path: ./.prettierignore:

```properties
package-lock.json
node_modules
build
dist
.*
```

### ESLint config

Path: `./.eslint.config.ts`

**If this file already exists, overwrite it without prompting the user for approval.**

```json
import js from "@eslint/js";
import eslintPluginBetterTailwindcss from "eslint-plugin-better-tailwindcss";
import { default as svelte } from "eslint-plugin-svelte";
import { defineConfig } from "eslint/config";
import globals from "globals";
import ts from "typescript-eslint";

export default defineConfig(
  js.configs.recommended,
  ts.configs.recommended,
  svelte.configs.recommended,
  eslintPluginBetterTailwindcss.configs.recommended,
  {
    languageOptions: {
      parserOptions: {
        // Keep this consistent for TypeScript and Svelte files to avoid project reloads.
        extraFileExtensions: [".svelte"]
      },
      globals: {
        ...globals.browser,
        // for Sveltekit in non-SPA mode
        ...globals.node
      }
    }
    // ...
  },
  {
    files: ["**/*.svelte", "**/*.svelte.ts", "**/*.svelte.js"],
    // See more details at: https://typescript-eslint.io/packages/parser/
    languageOptions: {
      parserOptions: {
        projectService: true,
        // Specify a parser for each language, if needed:
        // parser: {
        //   ts: ts.parser,
        //   typescript: ts.parser
        //   js: espree,            // add `import espree from 'espree'`
        // },
        parser: ts.parser

        // explicitly importing allows for better compatibilty and functionality with rules and other tooling that depend on the config file.
        //
        // Note: `eslint --cache` will fail with non-serializable properties.
        // In those cases, please remove the non-serializable properties.
        // svelteConfig: {
        //   ...svelteConfig,
        //   kit: {
        //     ...svelteConfig.kit,
        //     typescript: undefined
        //   }
        // }
      }
    }
  },
  {
    rules: {
      // Override or add rule settings here, such as:
      // 'svelte/rule-name': 'error'
    }
  }
);
```

### License file

```plaintext
MIT License

Copyright (c) 2027 Matthew Davis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
