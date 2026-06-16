"""Shared helpers for the PDF→MD pipeline: project paths + API key resolution."""
import os
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def get_api_key() -> str:
    """Typhoon OCR API key from $TYPHOON_OCR_API_KEY, or a .env file (cwd / repo root)."""
    key = os.environ.get("TYPHOON_OCR_API_KEY")
    if key:
        return key.strip()
    for env in (pathlib.Path(".env"), REPO_ROOT / ".env"):
        if env.exists():
            for line in env.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("TYPHOON_OCR_API_KEY"):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("ERROR: set TYPHOON_OCR_API_KEY (env var) or add it to a .env file. "
             "See .env.example.")


class Project:
    """A per-document working directory: input/ pdfx/ cache/ output/."""

    def __init__(self, root):
        self.root = pathlib.Path(root).resolve()
        if not self.root.exists():
            sys.exit(f"ERROR: project dir not found: {self.root}")
        self.input = self.root / "input"
        self.pdfx = self.root / "pdfx"
        self.cache = self.root / "cache"
        self.output = self.root / "output"

    @property
    def pdf(self) -> pathlib.Path:
        pdfs = sorted(self.input.glob("*.pdf"))
        if not pdfs:
            sys.exit(f"ERROR: no .pdf in {self.input}")
        return pdfs[0]

    @property
    def pdfx_md(self) -> pathlib.Path:
        mds = sorted(self.pdfx.glob("*.md"))
        if not mds:
            sys.exit(f"ERROR: no PDFX skeleton .md in {self.pdfx}")
        return mds[0]

    @property
    def pdfx_images(self) -> pathlib.Path:
        return self.pdfx / "images"

    @property
    def output_md(self) -> pathlib.Path:
        return self.output / "document.md"

    def cache_page(self, pg: int) -> pathlib.Path:
        return self.cache / f"p{pg:03d}.md"

    def ensure_dirs(self):
        self.cache.mkdir(parents=True, exist_ok=True)
        self.output.mkdir(parents=True, exist_ok=True)


def project_from_argv() -> "Project":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {pathlib.Path(sys.argv[0]).name} <project_dir>\n"
                 f"  e.g. python {sys.argv[0]} projects/electrical-manual")
    return Project(sys.argv[1])
