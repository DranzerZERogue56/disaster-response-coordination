#!/usr/bin/env python3
"""make_notices.py - regenerate THIRD-PARTY-NOTICES.md and docs/sbom.cdx.json from the hash-pinned lockfiles.

    python tools/make_notices.py            # rewrite both files
    python tools/make_notices.py --check    # exit 1 and name the stale or missing file; writes nothing

Inputs: requirements.txt (scope "runtime"), requirements-dev.txt (scope "test" for packages not in the
runtime file) and requirements-audit.txt (scope "audit"). Names, versions and sha256 hashes come from the
lockfiles only. Licences come from LICENSE_TABLE below (every entry was read from real package metadata or
the package's licence text and names the page it was checked against). Where a package is installed at the
pinned version, its metadata (License-Expression, License, Classifiers) is also read and cross-checked
against the table; a contradiction is an error (exit 2 when generating, exit 1 with --check). The generated
files never depend on what happens to be installed, so --check gives the same answer on Windows, on a Linux
CI runner and on a machine with an empty virtual environment.

A package missing from the table, and not installed at the pinned version with an unambiguous licence,
is written as UNVERIFIED rather than guessed. Add it to LICENSE_TABLE after reading its licence.
"""
import json
import re
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCKFILES = (("runtime", "requirements.txt"), ("test", "requirements-dev.txt"), ("audit", "requirements-audit.txt"))
NOTICES_PATH = "THIRD-PARTY-NOTICES.md"
SBOM_PATH = "docs/sbom.cdx.json"
APP_NAME = "disaster-response-coordination"
UNVERIFIED = "UNVERIFIED"

# name -> (SPDX licence expression, version the licence was verified at, page it was checked against).
# Verified 2026-11-29 from the METADATA (License-Expression / License / Classifier) and the licence text of
# the named version: read from the project's virtual environment for installed packages, and from the
# wheel downloaded with "pip download --no-deps" for filelock 4.2.12 and platformdirs 4.14.7.
# Classifier-only "BSD License" entries (colorama, itsdangerous, jinja2) were settled as BSD-3-Clause by
# reading the licence text, which has the "Neither the name of ..." clause.
_PYPI = "https://pypi.org/project/{}/{}/"
_ENTRIES = (
    ("argon2-cffi", "25.1.0", "MIT"),
    ("argon2-cffi-bindings", "26.2.0", "MIT"),
    ("blinker", "1.9.0", "MIT"),
    ("boolean-py", "5.0", "BSD-2-Clause"),
    ("cachecontrol", "0.15.0", "Apache-2.0"),
    ("certifi", "2026.10.23", "MPL-2.0"),
    ("cffi", "2.1.1", "MIT-0"),
    ("charset-normalizer", "3.5.2", "MIT"),
    ("click", "8.5.0", "BSD-3-Clause"),
    ("colorama", "0.4.6", "BSD-3-Clause"),
    ("coverage", "7.17.0", "Apache-2.0"),
    ("cyclonedx-python-lib", "11.12.0", "Apache-2.0"),
    ("defusedxml", "0.7.1", "PSF-2.0"),
    ("filelock", "4.2.12", "MIT"),
    ("flask", "3.1.3", "BSD-3-Clause"),
    ("hypothesis", "6.170.14", "MPL-2.0"),
    ("idna", "3.20", "BSD-3-Clause"),
    ("iniconfig", "2.3.1", "MIT"),
    ("itsdangerous", "2.2.0", "BSD-3-Clause"),
    ("jinja2", "3.1.6", "BSD-3-Clause"),
    ("license-expression", "30.4.4", "Apache-2.0"),
    ("markdown-it-py", "4.3.0", "MIT"),
    ("markupsafe", "3.0.4", "BSD-3-Clause"),
    ("mdurl", "0.1.2", "MIT"),
    ("msgpack", "1.2.4", "Apache-2.0"),
    ("packageurl-python", "0.17.6", "MIT"),
    ("packaging", "26.3", "Apache-2.0 OR BSD-2-Clause"),
    ("pip-api", "0.0.35", "Apache-2.0"),
    ("pip-audit", "2.10.1", "Apache-2.0"),
    ("pip-requirements-parser", "32.0.1", "MIT"),
    ("platformdirs", "4.14.7", "MIT"),
    ("pluggy", "1.7.0", "MIT"),
    ("py-serializable", "2.2.0", "Apache-2.0"),
    ("pycparser", "3.12", "BSD-3-Clause"),
    ("pygments", "2.21.0", "BSD-2-Clause"),
    ("pyparsing", "3.3.3", "MIT"),
    ("pytest", "9.1.1", "MIT"),
    ("pytest-cov", "7.1.0", "MIT"),
    ("requests", "2.34.2", "Apache-2.0"),
    ("rich", "15.0.0", "MIT"),
    ("ruff", "0.17.2", "MIT"),
    ("sortedcontainers", "2.4.0", "Apache-2.0"),
    ("tomli", "2.5.0", "MIT"),
    ("tomli-w", "1.2.0", "MIT"),
    ("typing-extensions", "4.16.0", "PSF-2.0"),
    ("urllib3", "2.8.0", "MIT"),
    ("werkzeug", "3.1.9", "BSD-3-Clause"),
)
LICENSE_TABLE = {name: (spdx, version, _PYPI.format(name, version)) for name, version, spdx in _ENTRIES}

PURPOSE = {
    "argon2-cffi": "Argon2id password hashing for dispatcher logins",
    "argon2-cffi-bindings": "Low-level Argon2 C bindings used by argon2-cffi",
    "blinker": "Signal dispatch used by Flask",
    "boolean-py": "Boolean expression parser used by license-expression (pip-audit chain)",
    "cachecontrol": "HTTP response caching used by pip-audit",
    "coverage": "Line coverage measurement used by pytest-cov",
    "certifi": "CA certificate bundle used by requests when pip-audit calls the advisory service",
    "cffi": "C foreign function interface used by the Argon2 bindings",
    "charset-normalizer": "Character set detection used by requests (pip-audit chain)",
    "click": "Command line toolkit used by Flask",
    "colorama": "Coloured terminal output on Windows for pytest (not installed on Linux)",
    "cyclonedx-python-lib": "CycloneDX model library used by pip-audit",
    "defusedxml": "Safe XML parsing used by py-serializable (pip-audit chain)",
    "filelock": "File locking used by cachecontrol (pip-audit chain)",
    "flask": "Web framework serving the dispatcher UI and the reports API",
    "hypothesis": "Property-based testing library for the test suite",
    "idna": "Internationalised domain names used by requests (pip-audit chain)",
    "iniconfig": "INI file parsing used by pytest",
    "itsdangerous": "Signed cookies and tokens used by Flask sessions",
    "jinja2": "HTML templating used by Flask",
    "license-expression": "Licence expression parsing used by cyclonedx-python-lib",
    "markdown-it-py": "Markdown parser used by rich (pip-audit chain)",
    "markupsafe": "HTML escaping used by Jinja2 and Werkzeug",
    "mdurl": "URL helpers used by markdown-it-py",
    "msgpack": "MessagePack serialisation used by cachecontrol (pip-audit chain)",
    "packageurl-python": "Package URL (purl) handling used by cyclonedx-python-lib",
    "packaging": "Version and specifier handling used by pytest, pip-audit and pip-requirements-parser",
    "pip-api": "Programmatic pip interface used by pip-audit",
    "pip-audit": "Scans the lockfile for packages with known vulnerabilities",
    "pip-requirements-parser": "Requirements file parser used by pip-audit",
    "platformdirs": "Per-user cache directory lookup used by pip-audit",
    "pluggy": "Plugin system used by pytest",
    "py-serializable": "Object serialisation used by cyclonedx-python-lib",
    "pycparser": "C parser used by cffi",
    "pygments": "Syntax highlighting used by pytest and rich",
    "pyparsing": "Parsing library used by pip-requirements-parser",
    "pytest": "Test runner for the 800-plus test suite",
    "pytest-cov": "Coverage measurement and the 90 percent gate in pytest",
    "requests": "HTTP client used by pip-audit to reach the advisory service",
    "rich": "Terminal formatting used by pip-audit",
    "ruff": "Linter and security rule checker run by ./script/lint",
    "sortedcontainers": "Sorted collections used by Hypothesis and cyclonedx-python-lib",
    "tomli": "TOML reading used by pip-audit",
    "tomli-w": "TOML writing used by pip-audit",
    "typing-extensions": "Typing backports used by cyclonedx-python-lib",
    "urllib3": "HTTP connection pooling used by requests",
    "werkzeug": "WSGI toolkit underneath Flask: routing, requests, the development server",
}

# SPDX id -> (classifier-derived candidate sets) for metadata that has no License-Expression.
_ALIASES = {"apache 2.0": "Apache-2.0", "apache-2.0": "Apache-2.0", "mit": "MIT", "psfl": "PSF-2.0",
            "bsd-2-clause": "BSD-2-Clause", "bsd-3-clause": "BSD-3-Clause", "mpl-2.0": "MPL-2.0"}
_CLASSIFIERS = {
    "License :: OSI Approved :: MIT License": {"MIT"},
    "License :: OSI Approved :: BSD License": {"BSD-2-Clause", "BSD-3-Clause"},
    "License :: OSI Approved :: Apache Software License": {"Apache-2.0"},
    "License :: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0)": {"MPL-2.0"},
    "License :: OSI Approved :: Python Software Foundation License": {"PSF-2.0"},
}
_LICENSE_FIELD_MAX = 40  # longer values are the licence text pasted into the field, not an identifier

OBLIGATIONS = {
    "MIT": "Keep the copyright notice and the permission notice in all copies or substantial portions of the "
           "software. No NOTICE file, no source-offer, no change-statement. Fine for a closed or open product.",
    "MIT-0": "None. MIT-0 is MIT with the attribution requirement removed: no notice has to be kept. "
             "(We still list it so the inventory is complete.)",
    "BSD-2-Clause": "Redistributions of source must retain the copyright notice, the two conditions and the "
                    "disclaimer. Redistributions in binary form must reproduce them in the documentation or other "
                    "materials supplied with the distribution.",
    "BSD-3-Clause": "Same as BSD-2-Clause, plus a third clause: the names of the copyright holders and "
                    "contributors may not be used to endorse or promote a product derived from the software "
                    "without written permission.",
    "Apache-2.0": "Give recipients a copy of the licence text. Retain copyright, patent, trademark and "
                  "attribution notices in any source form you distribute. If the package ships a NOTICE file, "
                  "carry its attribution text into a NOTICE of your own distribution. Files you modify must carry "
                  "notices that state changes you made. The licence includes a patent grant that ends for anyone "
                  "who sues over a patent in the work.",
    "Apache-2.0 OR BSD-2-Clause": "Dual licensed; the recipient may use either. Complying with BSD-2-Clause "
                                  "(keep copyright, conditions and disclaimer) is enough; Apache-2.0 terms apply "
                                  "only if that option is chosen.",
    "MPL-2.0": "Weak, file-level copyleft. If you modify a covered file and distribute it, those modified files "
               "stay under MPL-2.0 and their source must be made available, with the licence notice kept. "
               "Using the package unmodified as a library, or linking it into a larger work under another "
               "licence, does not extend MPL-2.0 to your own files.",
    "PSF-2.0": "Python Software Foundation licence: keep the PSF copyright notice and the licence text in "
               "copies you distribute. No copyleft; derived works may be under other terms.",
}

PROJECT_NOTES = (
    "- markdown-it-py also ships `LICENSE.markdown-it` (MIT, copyright of the original markdown-it authors) next "
    "to its own licence, and mdurl's licence file covers MIT code adapted from Joyent's Node.js `url` module. "
    "Both are MIT; the notices travel with the installed package. (Observed in the installed 4.3.0 and 0.1.2 "
    "metadata folders.)\n"
    "- license-expression's metadata says Apache-2.0, and its installed folder also carries a CC-BY-4.0 licence "
    "file for the licence-data files it bundles. It is an audit-only package; the CC-BY-4.0 obligation "
    "(attribution) is not reviewed further here. UNVERIFIED beyond the file names seen in the 30.4.4 install.\n"
    "- `tools/check_config.py` is copied unmodified from the course repository "
    "`litman-books/capstone-project-code`, folder `14-deployment-reproducibility-and-the-handoff/code`, retrieved "
    "2026-12-07, SHA-256 `98822530306f2de89c5170e3a626cfe5e850fcaff1b66a5cd8e1760aa6f33a2b`. No licence is stated "
    "in that folder (checked in the folder listing only). It is a development and CI tool, is not redistributed with "
    "the application, and the project's own licence does not cover it.\n"
)


def normalise(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_lock(text):
    """Return {normalised name: {"version", "hashes"}} from a pip-compile --generate-hashes file."""
    found, current = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("--hash=sha256:"):
            if current is None:
                raise ValueError(f"hash line with no package before it: {line[:40]}")
            current["hashes"].append(line.split(":", 1)[1].rstrip(" \\"))
            continue
        pin = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?==([^\s;\\]+)", line)
        if not pin:
            raise ValueError(f"not a pinned requirement (expected name==version): {line.split()[0]}")
        current = {"version": pin.group(2), "hashes": []}
        found[normalise(pin.group(1))] = current
    return found


def load_components(root=ROOT):
    """Merge the three lockfiles: one component per package, scopes in runtime, test, audit order."""
    merged = {}
    for scope, filename in LOCKFILES:
        for name, info in parse_lock((Path(root) / filename).read_text(encoding="utf-8")).items():
            have = merged.get(name)
            if have is None:
                merged[name] = {"name": name, "version": info["version"], "hashes": list(info["hashes"]), "scopes": [scope]}
                continue
            if have["version"] != info["version"]:
                raise ValueError(f"{name} is pinned to {have['version']} and {info['version']} in different lockfiles ({filename})")
            have["hashes"] += [h for h in info["hashes"] if h not in have["hashes"]]
            if scope not in have["scopes"] and "runtime" not in have["scopes"]:
                have["scopes"].append(scope)
    return [merged[name] for name in sorted(merged)]


def metadata_candidates(meta, classifiers):
    """SPDX ids a package's own metadata allows, or None when it says nothing usable."""
    expression = (meta.get("License-Expression") or "").strip()
    if expression:
        return {expression}
    field = (meta.get("License") or "").strip()
    if field and len(field) <= _LICENSE_FIELD_MAX and "\n" not in field and field.lower() in _ALIASES:
        return {_ALIASES[field.lower()]}
    found = set()
    for classifier in classifiers:
        found |= _CLASSIFIERS.get(classifier, set())
    return found or None


def installed_candidates(name, version):
    """Licence candidates from the installed distribution, only when it is installed at the pinned version."""
    try:
        dist = metadata.distribution(name)
    except metadata.PackageNotFoundError:
        return None
    if dist.version != version:
        return None
    return metadata_candidates(dist.metadata, dist.metadata.get_all("Classifier") or [])


def resolve_license(name, version, installed):
    """Return (spdx or UNVERIFIED, problem or None). The table decides; installed metadata cross-checks it."""
    entry = LICENSE_TABLE.get(name)
    if entry and entry[1] == version:
        spdx = entry[0]
        if installed and spdx not in installed:
            return spdx, f"{name} {version}: table says {spdx} but installed metadata says {', '.join(sorted(installed))}"
        return spdx, None
    if installed and len(installed) == 1:
        return next(iter(installed)), None
    return UNVERIFIED, None


def resolve_all(components, installed=installed_candidates):
    out = []
    for comp in components:
        spdx, problem = resolve_license(comp["name"], comp["version"], installed(comp["name"], comp["version"]))
        out.append({**comp, "license": spdx, "problem": problem})
    return out


def purl(comp):
    return f"pkg:pypi/{comp['name']}@{comp['version']}"


def source_url(comp):
    return _PYPI.format(comp["name"], comp["version"])


def render_sbom(components):
    items = []
    for comp in components:
        if comp["license"] == UNVERIFIED:
            licenses = [{"license": {"name": UNVERIFIED}}]
        elif " OR " in comp["license"] or " AND " in comp["license"]:
            licenses = [{"expression": comp["license"]}]
        else:
            licenses = [{"license": {"id": comp["license"]}}]
        item = {
            "type": "library",
            "bom-ref": purl(comp),
            "name": comp["name"],
            "version": comp["version"],
            "scope": "required" if "runtime" in comp["scopes"] else "optional",
            "purl": purl(comp),
            "licenses": licenses,
        }
        if comp["hashes"]:
            item["hashes"] = [{"alg": "SHA-256", "content": h} for h in comp["hashes"]]
        item["properties"] = [{"name": "dispatcher:scope", "value": ", ".join(comp["scopes"])}]
        items.append(item)
    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "tools": {"components": [{"type": "application", "name": "tools/make_notices.py"}]},
            "component": {"type": "application", "bom-ref": APP_NAME, "name": APP_NAME},
        },
        "components": items,
    }
    return json.dumps(bom, indent=2) + "\n"


def _cell(text):
    return text.replace("|", "\\|")


def render_notices(components):
    runtime = [c for c in components if "runtime" in c["scopes"]]
    dev_only = [c for c in components if "runtime" not in c["scopes"]]
    lines = [
        "# Third-party notices",
        "",
        "Generated by `python tools/make_notices.py` from `requirements.txt`, `requirements-dev.txt` and "
        "`requirements-audit.txt`. Do not edit by hand; `python tools/make_notices.py --check` fails (locally and in CI) "
        "when this file or `docs/sbom.cdx.json` no longer matches the lockfiles. The machine-readable inventory "
        "(CycloneDX 1.5, with purls and sha256 hashes) is `docs/sbom.cdx.json`.",
        "",
        "The project's own licence is in `LICENSE`. This repository contains one copied third-party file, the "
        "course's configuration checker `tools/check_config.py` (see Other observations below); every package "
        "below is installed from PyPI with `pip install --require-hashes` and is not stored here.",
        "",
        f"**{len(runtime)} runtime packages** are installed by a deployment (`requirements.txt`). "
        f"**{len(dev_only)} more** are used only by developers and the CI audit job: tests, linter, coverage and "
        "the vulnerability scanner. Those are not redistributed with the application and are not installed in "
        "production, so the notice duties below do not arise from them unless someone repackages the development "
        "environment.",
        "",
        "| Package | Version | Scope | Licence (SPDX) | What it is for | Source |",
        "|---|---|---|---|---|---|",
    ]
    for comp in components:
        lines.append("| {} | {} | {} | {} | {} | {} |".format(
            comp["name"], comp["version"], ", ".join(comp["scopes"]), _cell(comp["license"]),
            _cell(PURPOSE.get(comp["name"], "(purpose not recorded)")), source_url(comp)))
    lines += ["", "Scope: `runtime` is installed in production; `test` is the development and test tooling; "
                  "`audit` is the dependency-audit job only. A package in two lockfiles shows each scope that applies.", ""]

    lines += ["## Obligations", ""]
    lines += [
        "What each licence found above actually requires of someone who distributes the software or a bundle "
        "containing these packages (a container image, a zip of the installed environment). Installing them "
        "from PyPI and running them, as a deployment from the lockfile does, hands the licence files to the "
        "installation: each package's `*.dist-info` folder in site-packages keeps its licence text. The full "
        "text of each licence is therefore kept by pip with every installed copy, and is linked for each "
        "package from the Source column (the PyPI page of that exact version). This file does not paste the "
        "texts; if you build an image or archive that contains the packages, keep those `dist-info` folders in it.",
        "",
    ]
    by_license = {}
    for comp in components:
        by_license.setdefault(comp["license"], []).append(comp)
    for spdx in sorted(by_license):
        names = ", ".join(f"{c['name']} ({'runtime' if 'runtime' in c['scopes'] else 'dev-only'})" for c in by_license[spdx])
        lines.append(f"### {spdx}")
        lines.append("")
        lines.append(f"Packages: {names}.")
        lines.append("")
        if spdx == UNVERIFIED:
            lines.append("UNVERIFIED: the licence of these packages could not be confirmed from the table in "
                         "`tools/make_notices.py` or from installed metadata at the pinned version. Read the "
                         "licence, add the package to `LICENSE_TABLE`, and regenerate. Treat the obligations as "
                         "unknown until then.")
        else:
            lines.append(OBLIGATIONS.get(spdx, f"UNVERIFIED: no obligation text is recorded for {spdx}; read the licence."))
        lines.append("")
    lines += ["### Not redistributed", "",
              "These packages are used only in development, testing or the CI audit job and are not redistributed "
              "with the application: " + (", ".join(c["name"] for c in dev_only) or "none") + ".", ""]
    lines += ["### Other observations", "", PROJECT_NOTES]
    lines += ["### Where each package's licence was verified", "",
              "Every licence in the table above is recorded in `LICENSE_TABLE` in `tools/make_notices.py` together "
              "with the version it was checked at; the check read the package's own metadata (`License-Expression`, "
              "`License`, trove classifiers) and, for classifier-only \"BSD License\" entries, the licence text. "
              "When a package is installed at the pinned version the tool re-reads its metadata and refuses to "
              "generate if it contradicts the table.", ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def _norm(text):
    return text.replace("\r\n", "\n")


def main(argv=None, root=ROOT, installed=installed_candidates):
    args = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in args
    unknown = [a for a in args if a != "--check"]
    if unknown:
        print(f"usage: make_notices.py [--check]  (unknown option: {unknown[0]})", file=sys.stderr)
        return 2
    root = Path(root)
    try:
        components = resolve_all(load_components(root), installed)
    except (ValueError, OSError) as exc:
        print(f"make_notices: cannot read the lockfiles: {exc}", file=sys.stderr)
        return 2
    problems = [c["problem"] for c in components if c["problem"]]
    for problem in problems:
        print(f"make_notices: licence mismatch: {problem}", file=sys.stderr)
    wanted = {NOTICES_PATH: render_notices(components), SBOM_PATH: render_sbom(components)}
    if check:
        bad = False
        for rel, text in wanted.items():
            path = root / rel
            if not path.is_file():
                print(f"make_notices: {rel} is missing; run python tools/make_notices.py", file=sys.stderr)
                bad = True
            elif _norm(path.read_text(encoding="utf-8")) != text:
                print(f"make_notices: {rel} is stale (it no longer matches the lockfiles); "
                      "run python tools/make_notices.py and commit the result", file=sys.stderr)
                bad = True
        if problems:
            bad = True
        if not bad:
            print(f"make_notices: {NOTICES_PATH} and {SBOM_PATH} are current ({len(components)} packages)")
        return 1 if bad else 0
    if problems:
        return 2
    for rel, text in wanted.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        print(f"make_notices: wrote {rel}")
    unverified = [c["name"] for c in components if c["license"] == UNVERIFIED]
    if unverified:
        print(f"make_notices: UNVERIFIED licences: {', '.join(unverified)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
