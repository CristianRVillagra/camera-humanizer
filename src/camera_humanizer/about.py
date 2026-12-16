"""Name, version and credits. Single source for the panel and the docs checks.

Keep ``VERSION`` in sync with ``blender_manifest.toml`` (a test checks it).
"""

NAME = "Camera Humanizer"
VERSION = (1, 0, 0)
AUTHOR = "Cristián R. Villagra"
WEBSITE_URL = "https://cristianvillagra.com"
REPOSITORY_URL = "https://github.com/CristianRVillagra/camera-humanizer"
DOCS_URL = REPOSITORY_URL + "#readme"
ISSUES_URL = REPOSITORY_URL + "/issues"


def version_string() -> str:
    return ".".join(str(v) for v in VERSION)
