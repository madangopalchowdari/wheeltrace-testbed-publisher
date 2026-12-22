"""Build real distributions, then write the evidence that the cases use.

The files are real. The registry answers are simulated, because this package is never uploaded.
They are marked as synthetic, and so is every report that uses them.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

NAME, VERSION = "wheeltrace_testbed_publisher", "1.0"
WHEELTRACE = os.environ.get("WHEELTRACE", "wheeltrace")
PYTHONS = ("3.12", "3.13", "3.14")
DIST = Path("dist")


def platform_tag(python: str) -> str:
    code = "import sysconfig; print(sysconfig.get_platform())"
    found = subprocess.run(
        ["uv", "run", "--no-project", "--python", python, "python", "-c", code],
        check=True, capture_output=True, text=True,
    )  # fmt: skip
    return found.stdout.strip().replace("-", "_").replace(".", "_")


def promise() -> list[str]:
    """The release plan. It is worked out before the build and never read from dist/."""
    wheels = []
    for python in PYTHONS:
        tag = "cp" + python.replace(".", "")
        wheels.append(f"{NAME}-{VERSION}-{tag}-{tag}-{platform_tag(python)}.whl")
    return [*wheels, f"{NAME}-{VERSION}.tar.gz"]


def build() -> None:
    subprocess.run(["uv", "build", "--sdist", "--quiet"], check=True)
    for python in PYTHONS:
        subprocess.run(["uv", "build", "--wheel", "--quiet", "--python", python], check=True)


def inventory(folder: Path, output: str) -> list[dict[str, object]]:
    subprocess.run(
        [WHEELTRACE, "inventory", "--config", "wheeltrace.toml", "--dist", folder,
         "--output", output, "--quiet"], check=True)  # fmt: skip
    return json.loads(Path(output).read_text("utf-8"))["build"]["files"]


def seen(at_s: int, files: list[dict[str, object]]) -> dict[str, object]:
    return {
        "outcome": "listed", "offset_ms": at_s * 1000, "duration_ms": 0, "attempts": 1,
        "freshness": {"status": "unstated"}, "files": files,
    }  # fmt: skip


def failed(at_s: int) -> dict[str, object]:
    return {
        "outcome": "failed", "reason": "timeout", "offset_ms": at_s * 1000, "duration_ms": 0,
        "attempts": 1, "freshness": {"status": "unstated"},
    }  # fmt: skip


def registry(name: str, *observations: dict[str, object]) -> None:
    document = {
        "schema": "wheeltrace.registry", "schema_version": 1, "origin": "synthetic",
        "project": NAME.replace("_", "-"), "version": VERSION,
        "registry": {
            "adapter": "pypi-json/1", "base_offset_ms": 0, "interrupted": False,
            "observations": list(observations),
        },
    }  # fmt: skip
    Path(f"registry-{name}.json").write_text(json.dumps(document), encoding="utf-8")


def main() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    names = promise()
    quoted = "".join(f'  "{name}",\n' for name in names)
    Path("wheeltrace.toml").write_text(
        f'schema = 1\nproject = "{NAME}"\nversion = "{VERSION}"\ndeadline_s = 300\n'
        f"expected = [\n{quoted}]\n\n[policy]\nverify_content = true\n",
        encoding="utf-8",
    )
    build()
    files = inventory(DIST, "build.json")

    short = Path("dist-short")
    shutil.copytree(DIST, short)
    (short / names[1]).unlink()  # as if one build job had been skipped
    inventory(short, "build-short.json")

    registry("complete", seen(60, files))
    registry("partial-early", seen(60, files[:1]))
    registry("partial-late", seen(300, files[:1]))
    registry("recovered", seen(60, files[:1]), failed(120), seen(240, files))
    registry("unreachable", failed(0), failed(300))
    registry("yanked", seen(60, [files[0] | {"yanked": True}, *files[1:]]))
    registry("replaced", seen(60, [files[0] | {"sha256": "0" * 64}, *files[1:]]))
    registry("without-one", seen(300, [f for f in files if f["filename"] != names[1]]))


if __name__ == "__main__":
    main()
