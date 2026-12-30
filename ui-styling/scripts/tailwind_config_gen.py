#!/usr/bin/env python3
"""
Tailwind CSS v4 Theme Generator

Generate a CSS theme file (@import "tailwindcss", @plugin, @theme) with custom
colors, fonts, spacing, breakpoints, and plugin recommendations.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Valid npm package name pattern: optional @scope/, then package name with
# optional subpath. Only allows alphanumeric, hyphens, dots, underscores,
# and forward slashes — no quotes, parens, or semicolons.
_VALID_PLUGIN_NAME = re.compile(r'(@[a-zA-Z0-9_-]+/)?[a-zA-Z0-9_-]+(/[a-zA-Z0-9_.-]+)*')
# Theme names become part of CSS custom property names (--color-<name>).
_VALID_THEME_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
# Values are written verbatim into the @theme block, so block delimiters,
# quotes, backslashes and control characters could break out of a declaration.
_UNSAFE_CSS_VALUE = re.compile(r"[;{}<>\\\"'\x00-\x1f\x7f]")
# Font family names that can be written without quotes.
_BARE_FONT_FAMILY = re.compile(r"[A-Za-z][A-Za-z0-9-]*")

_RECOMMENDED_PLUGINS = ["@tailwindcss/typography", "@tailwindcss/forms"]

# Palette shade -> percentage of the base color kept in the mix. Shades above
# 500 mix the base with white; shades below 500 mix it with black. 500 is the
# base color itself.
_PALETTE_SHADES = {
    "50": 8,
    "100": 16,
    "200": 30,
    "300": 48,
    "400": 72,
    "500": 100,
    "600": 86,
    "700": 70,
    "800": 52,
    "900": 36,
    "950": 20,
}


def _check_theme_name(name: str) -> None:
    if not _VALID_THEME_NAME.fullmatch(name):
        raise ValueError(
            f"Invalid theme name: {name!r}. Use letters, digits, '-' or '_', "
            "starting with a letter or digit."
        )


def _check_css_value(value: str) -> None:
    if not value.strip() or _UNSAFE_CSS_VALUE.search(value):
        raise ValueError(
            f"Invalid CSS value: {value!r}. Values must be non-empty and may not "
            "contain ; { } < > quotes, backslashes or control characters."
        )


def _font_stack(families: List[str]) -> str:
    """Render font families as a CSS font stack, quoting names with spaces."""
    return ", ".join(
        family if _BARE_FONT_FAMILY.fullmatch(family) else f'"{family}"'
        for family in families
    )


class TailwindConfigGenerator:
    """Generate a Tailwind CSS v4 theme file."""

    def __init__(
        self,
        output_path: Optional[Path] = None,
        force: bool = False,
    ):
        """
        Initialize generator.

        Args:
            output_path: Output CSS file path (default: ./theme.css)
            force: If True, allow replacing an existing output file
        """
        self.output_path = output_path or Path.cwd() / "theme.css"
        self.force = force
        self.colors: Dict[str, str] = {}
        self.fonts: Dict[str, List[str]] = {}
        self.spacing: Dict[str, str] = {}
        self.breakpoints: Dict[str, str] = {}
        self.plugins: List[str] = []

    def add_colors(self, colors: Dict[str, str]) -> None:
        """
        Add custom colors to theme.

        Args:
            colors: Dict of color_name: color_value
                   Value can be hex (#3b82f6) or any CSS color (oklch(...))
        """
        for name, value in colors.items():
            _check_theme_name(name)
            _check_css_value(value)
        self.colors.update(colors)

    def add_color_palette(self, name: str, base_color: str) -> None:
        """
        Add full color palette (50-950 shades) for a base color.

        Shades are derived with color-mix() from the base color, so the
        generated file needs no color math at build time.

        Args:
            name: Color name (e.g., 'brand', 'primary')
            base_color: Base color in any CSS color format (e.g., '#3b82f6')
        """
        _check_theme_name(name)
        _check_css_value(base_color)
        for shade, percent in _PALETTE_SHADES.items():
            if shade == "500":
                value = base_color
            else:
                mix_with = "white" if int(shade) < 500 else "black"
                value = f"color-mix(in oklab, {base_color} {percent}%, {mix_with})"
            self.colors[f"{name}-{shade}"] = value

    def add_fonts(self, fonts: Dict[str, List[str]]) -> None:
        """
        Add custom font families.

        Args:
            fonts: Dict of font_type: [font_names]
                   e.g., {'sans': ['Inter', 'system-ui', 'sans-serif']}
        """
        for name, families in fonts.items():
            _check_theme_name(name)
            for family in families:
                _check_css_value(family)
        self.fonts.update(fonts)

    def add_spacing(self, spacing: Dict[str, str]) -> None:
        """
        Add custom spacing values.

        Args:
            spacing: Dict of name: value
                     e.g., {'18': '4.5rem', 'navbar': '4rem'}
        """
        for name, value in spacing.items():
            _check_theme_name(name)
            _check_css_value(value)
        self.spacing.update(spacing)

    def add_breakpoints(self, breakpoints: Dict[str, str]) -> None:
        """
        Add custom breakpoints.

        Args:
            breakpoints: Dict of name: width
                        e.g., {'3xl': '1920px', 'tablet': '768px'}
        """
        for name, width in breakpoints.items():
            _check_theme_name(name)
            _check_css_value(width)
        self.breakpoints.update(breakpoints)

    def add_plugins(self, plugins: List[str]) -> None:
        """
        Add plugin requirements.

        Args:
            plugins: List of plugin names
                    e.g., ['@tailwindcss/typography', '@tailwindcss/forms']
        """
        for plugin in plugins:
            if not _VALID_PLUGIN_NAME.fullmatch(plugin):
                raise ValueError(
                    f"Invalid plugin name: {plugin!r}. "
                    "Plugin names must be valid npm package names "
                    "(e.g. '@tailwindcss/typography')."
                )
        for plugin in plugins:
            if plugin not in self.plugins:
                self.plugins.append(plugin)

    def recommend_plugins(self) -> List[str]:
        """
        Get recommended Tailwind CSS v4 plugins.

        Container queries are built into v4 (@container), so they are not listed.

        Returns:
            List of recommended plugin package names
        """
        return list(_RECOMMENDED_PLUGINS)

    def is_empty(self) -> bool:
        """Return True if no theme variables were added."""
        return not (self.colors or self.fonts or self.spacing or self.breakpoints)

    def generate_config_string(self) -> str:
        """
        Generate the theme CSS file content.

        Returns:
            Theme file as string
        """
        blocks = ['@import "tailwindcss";']

        if self.plugins:
            blocks.append("\n".join(f'@plugin "{plugin}";' for plugin in self.plugins))

        declarations = [f"--color-{name}: {value}" for name, value in self.colors.items()]
        declarations += [
            f"--font-{name}: {_font_stack(families)}"
            for name, families in self.fonts.items()
        ]
        declarations += [f"--spacing-{name}: {value}" for name, value in self.spacing.items()]
        declarations += [
            f"--breakpoint-{name}: {value}" for name, value in self.breakpoints.items()
        ]
        if declarations:
            body = "\n".join(f"  {declaration};" for declaration in declarations)
            blocks.append(f"@theme {{\n{body}\n}}")

        return "\n\n".join(blocks) + "\n"

    def write_config(self) -> tuple[bool, str]:
        """
        Write theme CSS to file.

        Returns:
            Tuple of (success, message)
        """
        try:
            if self.output_path.exists() and not self.force:
                return (
                    False,
                    f"Theme file already exists: {self.output_path}. "
                    "Refusing to overwrite; re-run with --force only if this is intentional.",
                )

            self.output_path.write_text(self.generate_config_string(), encoding="utf-8")

            return True, f"Configuration written to {self.output_path}"

        except OSError as e:
            return False, f"Failed to write config: {e}"


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Generate a Tailwind CSS v4 theme file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate theme.css in the current directory
  python tailwind_config_gen.py --colors brand:#3b82f6

  # Add custom fonts
  python tailwind_config_gen.py --fonts "display:Playfair Display,serif"

  # Add custom spacing and breakpoints
  python tailwind_config_gen.py --spacing navbar:4rem --breakpoints 3xl:1920px

  # Add recommended plugins
  python tailwind_config_gen.py --plugins --output src/theme.css
        """,
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Output CSS file path (default: ./theme.css)",
    )

    parser.add_argument(
        "--colors",
        nargs="*",
        metavar="NAME:VALUE",
        help="Custom colors (e.g., brand:#3b82f6)",
    )

    parser.add_argument(
        "--fonts",
        nargs="*",
        metavar="TYPE:FAMILY",
        help="Custom fonts (e.g., sans:'Inter,system-ui')",
    )

    parser.add_argument(
        "--spacing",
        nargs="*",
        metavar="NAME:VALUE",
        help="Custom spacing (e.g., navbar:4rem)",
    )

    parser.add_argument(
        "--breakpoints",
        nargs="*",
        metavar="NAME:WIDTH",
        help="Custom breakpoints (e.g., 3xl:1920px)",
    )

    parser.add_argument(
        "--plugins",
        action="store_true",
        help="Add recommended plugins",
    )

    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate config without writing file",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing output file",
    )

    args = parser.parse_args()

    # Initialize generator
    generator = TailwindConfigGenerator(
        output_path=args.output,
        force=args.force,
    )

    try:
        # Add custom colors
        if args.colors:
            colors = {}
            for color_spec in args.colors:
                try:
                    name, value = color_spec.split(":", 1)
                    colors[name] = value
                except ValueError:
                    print(f"Invalid color spec: {color_spec}", file=sys.stderr)
                    sys.exit(1)
            generator.add_colors(colors)

        # Add custom fonts
        if args.fonts:
            fonts = {}
            for font_spec in args.fonts:
                try:
                    font_type, family = font_spec.split(":", 1)
                    fonts[font_type] = [f.strip().strip("'\"") for f in family.split(",")]
                except ValueError:
                    print(f"Invalid font spec: {font_spec}", file=sys.stderr)
                    sys.exit(1)
            generator.add_fonts(fonts)

        # Add custom spacing
        if args.spacing:
            spacing = {}
            for spacing_spec in args.spacing:
                try:
                    name, value = spacing_spec.split(":", 1)
                    spacing[name] = value
                except ValueError:
                    print(f"Invalid spacing spec: {spacing_spec}", file=sys.stderr)
                    sys.exit(1)
            generator.add_spacing(spacing)

        # Add custom breakpoints
        if args.breakpoints:
            breakpoints = {}
            for bp_spec in args.breakpoints:
                try:
                    name, width = bp_spec.split(":", 1)
                    breakpoints[name] = width
                except ValueError:
                    print(f"Invalid breakpoint spec: {bp_spec}", file=sys.stderr)
                    sys.exit(1)
            generator.add_breakpoints(breakpoints)

        # Add recommended plugins
        if args.plugins:
            recommended = generator.recommend_plugins()
            generator.add_plugins(recommended)
            print(f"Added recommended plugins: {', '.join(recommended)}")
            print("\nInstall with:")
            print(f"  npm install -D {' '.join(recommended)}")
    except ValueError as e:
        print(f"Validation failed: {e}", file=sys.stderr)
        sys.exit(1)

    if generator.is_empty():
        print("Warning: No theme variables defined")

    # Validate only mode
    if args.validate_only:
        print("Configuration valid")
        print("\nGenerated theme:")
        print(generator.generate_config_string())
        sys.exit(0)

    # Write config
    success, message = generator.write_config()
    print(message, file=sys.stdout if success else sys.stderr)
    if success:
        print("\nNext: import the theme from the main CSS file (tailwind.css in components.json):")
        print('  @import "tailwindcss";')
        print(f'  @import "./{generator.output_path.name}";')
        print("Adjust the relative path if the main CSS file is in another folder.")
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
