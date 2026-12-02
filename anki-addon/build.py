"""Build the installable JFZ Study Companion add-on archive."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def main():
    source = Path(__file__).resolve().parent
    destination = source.parent / "dist" / "jfz-study-companion.ankiaddon"
    destination.parent.mkdir(exist_ok=True)
    files = [source / "manifest.json", *sorted((source / "jfz_furigana").glob("*.py")),
             *sorted((source / "jfz_furigana" / "media").glob("*.svg"))]
    with ZipFile(destination, "w") as archive:
        for path in files:
            archive.writestr(ZipInfo("media/" + path.name if path.suffix == ".svg" else path.name), path.read_bytes(), compress_type=ZIP_DEFLATED)
    print(destination)


if __name__ == "__main__":
    main()
