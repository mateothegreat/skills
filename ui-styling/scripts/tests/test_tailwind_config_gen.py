"""Tests for tailwind_config_gen.py"""

import subprocess
from pathlib import Path

import pytest

# Add parent directory to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from tailwind_config_gen import TailwindConfigGenerator

SCRIPT = Path(__file__).parent.parent / "tailwind_config_gen.py"


def run_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class TestTailwindConfigGenerator:
    """Test TailwindConfigGenerator class."""

    def test_init_default_output_path(self, tmp_path, monkeypatch):
        """The default output is theme.css in the current directory."""
        monkeypatch.chdir(tmp_path)
        generator = TailwindConfigGenerator()

        assert generator.output_path == tmp_path / "theme.css"
        assert generator.force is False

    def test_custom_output_path(self, tmp_path):
        """Test custom output path."""
        custom_path = tmp_path / "styles" / "theme.css"
        generator = TailwindConfigGenerator(output_path=custom_path)
        assert generator.output_path == custom_path

    def test_empty_theme_is_reported(self):
        """A generator with no theme variables reports it is empty."""
        generator = TailwindConfigGenerator()
        assert generator.is_empty() is True

        generator.add_spacing({"navbar": "4rem"})
        assert generator.is_empty() is False

    def test_add_colors(self):
        """Test adding custom colors."""
        generator = TailwindConfigGenerator()
        generator.add_colors({"brand": "#3b82f6", "accent": "#8b5cf6"})

        assert generator.colors["brand"] == "#3b82f6"
        assert generator.colors["accent"] == "#8b5cf6"

    def test_add_colors_multiple_times(self):
        """Test adding colors multiple times."""
        generator = TailwindConfigGenerator()

        generator.add_colors({"brand": "#3b82f6"})
        generator.add_colors({"accent": "#8b5cf6"})

        assert "brand" in generator.colors
        assert "accent" in generator.colors

    def test_add_color_palette_generates_all_shades(self):
        """A palette yields --color-<name>-50 through -950, with the base at 500."""
        generator = TailwindConfigGenerator()
        generator.add_color_palette("brand", "#3b82f6")

        shades = ["50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950"]
        for shade in shades:
            assert f"brand-{shade}" in generator.colors
        assert generator.colors["brand-500"] == "#3b82f6"

    def test_add_color_palette_mixes_light_and_dark_shades(self):
        """Shades are derived in CSS with color-mix, not with var() self-references."""
        generator = TailwindConfigGenerator()
        generator.add_color_palette("brand", "#3b82f6")

        assert generator.colors["brand-50"] == "color-mix(in oklab, #3b82f6 8%, white)"
        assert generator.colors["brand-950"] == "color-mix(in oklab, #3b82f6 20%, black)"
        assert "var(" not in " ".join(generator.colors.values())

    def test_add_fonts(self):
        """Test adding custom fonts."""
        generator = TailwindConfigGenerator()
        fonts = {
            "sans": ["Inter", "system-ui", "sans-serif"],
            "display": ["Playfair Display", "serif"]
        }
        generator.add_fonts(fonts)

        assert generator.fonts["sans"] == ["Inter", "system-ui", "sans-serif"]
        assert generator.fonts["display"] == ["Playfair Display", "serif"]

    def test_add_spacing(self):
        """Test adding custom spacing."""
        generator = TailwindConfigGenerator()
        generator.add_spacing({"18": "4.5rem", "navbar": "4rem"})

        assert generator.spacing["18"] == "4.5rem"
        assert generator.spacing["navbar"] == "4rem"

    def test_add_breakpoints(self):
        """Test adding custom breakpoints."""
        generator = TailwindConfigGenerator()
        generator.add_breakpoints({"3xl": "1920px", "tablet": "768px"})

        assert generator.breakpoints["3xl"] == "1920px"
        assert generator.breakpoints["tablet"] == "768px"

    def test_add_plugins(self):
        """Test adding plugins."""
        generator = TailwindConfigGenerator()
        generator.add_plugins(["@tailwindcss/typography", "@tailwindcss/forms"])

        assert "@tailwindcss/typography" in generator.plugins
        assert "@tailwindcss/forms" in generator.plugins

    def test_add_plugins_no_duplicates(self):
        """Test that adding same plugin twice doesn't duplicate."""
        generator = TailwindConfigGenerator()
        generator.add_plugins(["@tailwindcss/typography"])
        generator.add_plugins(["@tailwindcss/typography"])

        assert generator.plugins.count("@tailwindcss/typography") == 1

    @pytest.mark.parametrize(
        "plugin",
        [
            'x";@import "evil',
            "plugin}",
            "name with space",
            "tailwindcss\n",
            "@scope/",
            "a'b",
        ],
    )
    def test_add_plugins_rejects_invalid_names(self, plugin):
        """Plugin names are written into @plugin strings, so only npm-style names pass."""
        generator = TailwindConfigGenerator()

        with pytest.raises(ValueError, match="Invalid plugin name"):
            generator.add_plugins([plugin])
        assert generator.plugins == []

    def test_recommend_plugins(self):
        """Recommended plugins are the v4 typography and forms plugins."""
        generator = TailwindConfigGenerator()
        recommendations = generator.recommend_plugins()

        assert recommendations == ["@tailwindcss/typography", "@tailwindcss/forms"]

    def test_recommend_plugins_excludes_container_queries(self):
        """Container queries are built into Tailwind v4 and need no plugin."""
        generator = TailwindConfigGenerator()

        assert "@tailwindcss/container-queries" not in generator.recommend_plugins()

    @pytest.mark.parametrize(
        "name",
        ["", "has space", "brand;}", "-leading", "dot.name", "a/b"],
    )
    def test_add_colors_rejects_invalid_names(self, name):
        """Theme names become CSS custom property names, so they are validated."""
        generator = TailwindConfigGenerator()

        with pytest.raises(ValueError, match="Invalid theme name"):
            generator.add_colors({name: "#3b82f6"})

    @pytest.mark.parametrize(
        "value",
        [
            "red; } body { color: blue",
            "red}",
            "<script>",
            'url("x")',
            "red\nblue",
            "   ",
        ],
    )
    def test_add_colors_rejects_unsafe_values(self, value):
        """Values are written verbatim into @theme, so declarations cannot be broken out of."""
        generator = TailwindConfigGenerator()

        with pytest.raises(ValueError, match="Invalid CSS value"):
            generator.add_colors({"brand": value})
        assert generator.colors == {}

    def test_add_color_palette_rejects_unsafe_base(self):
        """The palette base color goes into color-mix() and is validated too."""
        generator = TailwindConfigGenerator()

        with pytest.raises(ValueError, match="Invalid CSS value"):
            generator.add_color_palette("brand", "#fff; --x: 1")

    def test_add_fonts_rejects_unsafe_family(self):
        """Font family names are validated before they are quoted into the stack."""
        generator = TailwindConfigGenerator()

        with pytest.raises(ValueError, match="Invalid CSS value"):
            generator.add_fonts({"sans": ["Inter;}", "sans-serif"]})

    def test_generate_config_string_structure(self):
        """The theme file imports tailwindcss, then declares plugins, then @theme."""
        generator = TailwindConfigGenerator()
        generator.add_colors({"brand": "#3b82f6"})
        generator.add_plugins(["@tailwindcss/typography"])

        css = generator.generate_config_string()

        assert css.startswith('@import "tailwindcss";\n')
        assert '@plugin "@tailwindcss/typography";' in css
        assert css.index('@plugin "@tailwindcss/typography";') < css.index("@theme {")
        assert "  --color-brand: #3b82f6;" in css
        assert css.endswith("}\n")

    def test_generate_config_string_no_js_config(self):
        """Tailwind v4 CSS output carries no JavaScript config syntax."""
        generator = TailwindConfigGenerator()
        generator.add_colors({"brand": "#3b82f6"})
        generator.add_plugins(["@tailwindcss/forms"])

        css = generator.generate_config_string()

        assert "module.exports" not in css
        assert "require(" not in css
        assert "@config" not in css
        assert "content:" not in css

    def test_generate_config_string_emits_every_theme_namespace(self):
        """Colors, fonts, spacing and breakpoints map to v4 theme namespaces."""
        generator = TailwindConfigGenerator()
        generator.add_colors({"brand": "#3b82f6"})
        generator.add_fonts({"display": ["Playfair Display", "serif"], "sans": ["Inter", "sans-serif"]})
        generator.add_spacing({"navbar": "4rem"})
        generator.add_breakpoints({"3xl": "1920px"})

        css = generator.generate_config_string()

        assert "  --color-brand: #3b82f6;" in css
        assert '  --font-display: "Playfair Display", serif;' in css
        assert "  --font-sans: Inter, sans-serif;" in css
        assert "  --spacing-navbar: 4rem;" in css
        assert "  --breakpoint-3xl: 1920px;" in css

    def test_generate_config_string_palette_shades(self):
        """Palette shades render as --color-<name>-<shade> declarations."""
        generator = TailwindConfigGenerator()
        generator.add_color_palette("brand", "#3b82f6")

        css = generator.generate_config_string()

        assert "  --color-brand-50: color-mix(in oklab, #3b82f6 8%, white);" in css
        assert "  --color-brand-500: #3b82f6;" in css
        assert "  --color-brand-950: color-mix(in oklab, #3b82f6 20%, black);" in css

    def test_generate_config_string_without_theme_has_no_theme_block(self):
        """An empty generator writes only the tailwindcss import."""
        generator = TailwindConfigGenerator()

        assert generator.generate_config_string() == '@import "tailwindcss";\n'

    def test_write_config(self, tmp_path):
        """Test writing configuration to file."""
        output_path = tmp_path / "theme.css"
        generator = TailwindConfigGenerator(output_path=output_path)

        success, message = generator.write_config()

        assert success is True
        assert output_path.exists()
        assert "written to" in message

    def test_write_config_creates_content(self, tmp_path):
        """Test that written theme contains expected content."""
        output_path = tmp_path / "theme.css"
        generator = TailwindConfigGenerator(output_path=output_path)
        generator.add_colors({"brand": "#3b82f6"})

        generator.write_config()

        content = output_path.read_text()
        assert content.startswith('@import "tailwindcss";')
        assert "--color-brand: #3b82f6;" in content

    def test_write_config_refuses_to_overwrite_existing_file(self, tmp_path):
        """Existing project theme must be preserved by default."""
        output_path = tmp_path / "theme.css"
        existing = "/* existing project theme */\n@import \"tailwindcss\";\n"
        output_path.write_text(existing)
        generator = TailwindConfigGenerator(output_path=output_path)

        success, message = generator.write_config()

        assert success is False
        assert "already exists" in message
        assert "--force" in message
        assert output_path.read_text() == existing

    def test_write_config_force_overwrites_existing_file(self, tmp_path):
        """An explicit force opt-in permits replacing an existing theme."""
        output_path = tmp_path / "theme.css"
        output_path.write_text("/* existing project theme */\n")
        generator = TailwindConfigGenerator(output_path=output_path, force=True)
        generator.add_colors({"brand": "#3b82f6"})

        success, message = generator.write_config()

        assert success is True
        assert "written to" in message
        assert "--color-brand" in output_path.read_text()

    def test_write_config_invalid_path(self):
        """Test writing config to invalid path."""
        generator = TailwindConfigGenerator(output_path=Path("/invalid/path/theme.css"))

        success, message = generator.write_config()

        assert success is False
        assert "Failed to write" in message


class TestTailwindConfigGeneratorCli:
    """Test the command line entry point."""

    def test_cli_writes_default_theme_css(self, tmp_path):
        """With no --output the theme is written to ./theme.css and next steps are printed."""
        result = run_cli(tmp_path, "--colors", "brand:#3b82f6")

        assert result.returncode == 0, result.stderr
        content = (tmp_path / "theme.css").read_text()
        assert "--color-brand: #3b82f6;" in content
        assert '@import "./theme.css";' in result.stdout
        assert "@config" not in result.stdout

    def test_cli_custom_output_path(self, tmp_path):
        """--output selects the file written."""
        (tmp_path / "styles").mkdir()
        result = run_cli(tmp_path, "--output", "styles/theme.css", "--colors", "brand:#3b82f6")

        assert result.returncode == 0, result.stderr
        assert "--color-brand" in (tmp_path / "styles" / "theme.css").read_text()

    def test_cli_removed_js_and_framework_flags(self, tmp_path):
        """JavaScript config and framework options no longer exist."""
        for flag in (["--js"], ["--framework", "nextjs"]):
            result = run_cli(tmp_path, *flag, "--colors", "brand:#3b82f6")

            assert result.returncode != 0
            assert not (tmp_path / "theme.css").exists()

    def test_cli_refuses_existing_theme_without_force(self, tmp_path):
        """The CLI must return non-zero and preserve an existing default target."""
        output_path = tmp_path / "theme.css"
        existing = "/* existing project theme */\n"
        output_path.write_text(existing)

        result = run_cli(tmp_path, "--colors", "brand:#3b82f6")

        assert result.returncode == 1
        assert "already exists" in result.stderr
        assert "--force" in result.stderr
        assert "Next:" not in result.stdout
        assert output_path.read_text() == existing

    def test_cli_force_overwrites_existing_theme(self, tmp_path):
        """The CLI must wire --force through to the generator."""
        output_path = tmp_path / "theme.css"
        output_path.write_text("/* existing project theme */\n")

        result = run_cli(tmp_path, "--colors", "brand:#3b82f6", "--force")

        assert result.returncode == 0, result.stderr
        assert "--color-brand" in output_path.read_text()

    def test_cli_plugins_flag_writes_recommended_plugins(self, tmp_path):
        """--plugins writes the recommended v4 plugins as @plugin lines."""
        result = run_cli(tmp_path, "--plugins")

        assert result.returncode == 0, result.stderr
        content = (tmp_path / "theme.css").read_text()
        assert '@plugin "@tailwindcss/typography";' in content
        assert '@plugin "@tailwindcss/forms";' in content
        assert "npm install -D @tailwindcss/typography @tailwindcss/forms" in result.stdout

    def test_cli_rejects_unsafe_value_without_writing(self, tmp_path):
        """Unsafe CSS values are reported as validation failures and nothing is written."""
        result = run_cli(tmp_path, "--colors", "brand:red;}body{")

        assert result.returncode == 1
        assert "Validation failed" in result.stderr
        assert not (tmp_path / "theme.css").exists()

    def test_cli_validate_only_prints_theme_without_writing(self, tmp_path):
        """--validate-only prints the generated theme and writes nothing."""
        result = run_cli(tmp_path, "--validate-only", "--colors", "brand:#3b82f6")

        assert result.returncode == 0, result.stderr
        assert "@theme {" in result.stdout
        assert not (tmp_path / "theme.css").exists()

    def test_cli_fonts_split_families(self, tmp_path):
        """Comma-separated families become a quoted-where-needed font stack."""
        result = run_cli(tmp_path, "--fonts", "display:Playfair Display,serif")

        assert result.returncode == 0, result.stderr
        assert '--font-display: "Playfair Display", serif;' in (tmp_path / "theme.css").read_text()
