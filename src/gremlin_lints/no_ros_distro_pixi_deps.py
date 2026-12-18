import re
import sys
from collections.abc import Iterator, Sequence
from enum import Enum
from pathlib import Path
from typing import Any, NamedTuple


if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


class RosDistro(str, Enum):
    HUMBLE = "humble"
    IRON = "iron"
    JAZZY = "jazzy"
    KILTED = "kilted"
    LYRICAL = "lyrical"
    ROLLING = "rolling"


class Offender(NamedTuple):
    path: Path
    name: str
    replacement: str


DISTRO_DEP = re.compile(
    rf"^ros-(?:{'|'.join(d.value for d in RosDistro)})-(?P<pkg>.+)$"
)
DEPENDENCY_TABLE_SUFFIX = "dependencies"


def distro_less_name(dependency: str) -> str | None:
    match = DISTRO_DEP.match(dependency)
    return f"ros2-{match['pkg']}" if match else None


def dependency_names(node: dict[str, Any]) -> Iterator[str]:
    for key, value in node.items():
        if not isinstance(value, dict):
            continue
        if key.endswith(DEPENDENCY_TABLE_SUFFIX):
            yield from value
        else:
            yield from dependency_names(value)


def find_offenders(path: Path) -> list[Offender]:
    manifest = tomllib.loads(path.read_text())
    offenders = []
    for name in dependency_names(manifest):
        replacement = distro_less_name(name)
        if replacement:
            offenders.append(Offender(path, name, replacement))
    return offenders


def format_offender(offender: Offender) -> str:
    return f"{offender.path}: {offender.name} -> {offender.replacement}"


def format_summary(offenders: Sequence[Offender]) -> str:
    return (
        f"Found {len(offenders)} distro-specific ROS dependenc"
        f"{'y' if len(offenders) == 1 else 'ies'}; "
        "use the distro-less ros2-<pkg> form instead."
    )


def main(argv: Sequence[str] | None = None) -> int:
    paths = [Path(arg) for arg in (sys.argv[1:] if argv is None else argv)]
    offenders = [o for path in paths for o in find_offenders(path)]
    if not offenders:
        return 0
    for offender in offenders:
        print(format_offender(offender))
    print(format_summary(offenders))
    return 1


if __name__ == "__main__":
    sys.exit(main())
