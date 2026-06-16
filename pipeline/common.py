"""Shared helpers for the PDF→MD pipeline: project paths + API key resolution."""
import os
import re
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


# Layout (flat, repo-root relative — REPO_ROOT is the dir holding input/ output/ cache/):
#     input/<base>.pdf                source PDF (one shared input/ folder)
#     cache/<doc>/p001.md ...         per-page OCR (gitignored, regenerable)
#     output/<doc>/
#         images/page-NNN.webp        page renders — the AI re-read reference
#         <base>.md                   merged knowledge base
#         README.md                   metadata + embedded QA reports
#
# Migration from the previous per-project layout (projects/<slug>/{input,cache,output}):
#     projects/<slug>/input/<base>.pdf   ->  input/<base>.pdf
#     projects/<slug>/cache/             ->  cache/<doc>/
#     projects/<slug>/output/            ->  output/<doc>/   (+ images/*.png -> *.webp)
# where <doc> is the output folder name (e.g. "002 High_Voltage_Engineering") and
# <base> is <doc> with any leading "NNN " numeric prefix stripped.
class Project:
    """One document in the flat repo layout (see the layout note above).

    Identify a project by its output folder. Pass either the path
    ("output/002 High_Voltage_Engineering") or just the doc name
    ("002 High_Voltage_Engineering"); both resolve to the same place.
    """

    def __init__(self, ref):
        p = pathlib.Path(ref)
        # Accept: a path to the output doc folder, or a bare doc name under output/.
        for cand in (p, REPO_ROOT / "output" / ref, REPO_ROOT / ref):
            if cand.exists():
                self.output = cand.resolve()
                break
        else:
            # New document: nothing on disk yet — default under output/ so build steps
            # (which call ensure_dirs) can create it. Reads will fail clearly if misnamed.
            self.output = (REPO_ROOT / "output" / pathlib.Path(ref).name).resolve()

        self.doc = self.output.name                       # "002 High_Voltage_Engineering"
        self.base = re.sub(r"^\d+\s+", "", self.doc)      # "High_Voltage_Engineering"
        self.root = self.output                           # back-compat: scripts use .root.name
        self.input = REPO_ROOT / "input"
        self.cache = REPO_ROOT / "cache" / self.doc
        self.images = self.output / "images"

    # ---- source materials ----

    @property
    def images_dir(self) -> pathlib.Path:
        return self.images

    @property
    def pdf(self) -> pathlib.Path:
        """Source PDF in input/ matching this doc's base name."""
        cand = self.input / f"{self.base}.pdf"
        if cand.exists():
            return cand
        for x in sorted(self.input.glob("*.pdf")):
            if x.stem == self.base:
                return x
        sys.exit(f"ERROR: source PDF not found: {cand}")

    # ---- deliverables ----

    @property
    def output_md(self) -> pathlib.Path:
        return self.output / f"{self.base}.md"

    # ---- intermediate (gitignored) ----

    def cache_page(self, pg: int) -> pathlib.Path:
        return self.cache / f"p{pg:03d}.md"

    def ensure_dirs(self):
        self.cache.mkdir(parents=True, exist_ok=True)
        self.images.mkdir(parents=True, exist_ok=True)
        self.output.mkdir(parents=True, exist_ok=True)


def project_from_argv() -> "Project":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {pathlib.Path(sys.argv[0]).name} <output-doc>\n"
                 f"  <output-doc> = the doc folder under output/\n"
                 f'  e.g. python {sys.argv[0]} "output/002 High_Voltage_Engineering"')
    return Project(sys.argv[1])
