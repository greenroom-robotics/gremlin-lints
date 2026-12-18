from pathlib import Path

import pytest

from gremlin_lints.no_ros_distro_pixi_deps import main

CLEAN = """
[dependencies]
ros2-rclcpp = "*"
ros-dev-tools = "*"
numpy = "*"
"""

NESTED = """
[dependencies]
numpy = "*"

[feature.dev.target.linux-64.host-dependencies]
ros-lyrical-rclcpp = "*"

[package.build.build-dependencies]
ros-humble-std-msgs = "*"

[pypi-dependencies]
ros-jazzy-foo = "*"
"""


def write(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def test_clean_file_passes(tmp_path, capsys):
    path = write(tmp_path, "pixi.toml", CLEAN)
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == ""


def test_nested_offenders_reported(tmp_path, capsys):
    path = write(tmp_path, "pixi.toml", NESTED)
    assert main([str(path)]) == 1
    out = capsys.readouterr().out.splitlines()
    assert f"{path}: ros-lyrical-rclcpp -> ros2-rclcpp" in out
    assert f"{path}: ros-humble-std-msgs -> ros2-std-msgs" in out
    assert f"{path}: ros-jazzy-foo -> ros2-foo" in out
    assert len(out) == 4


def test_ros_dev_tools_not_flagged(tmp_path):
    path = write(tmp_path, "pixi.toml", '[dependencies]\nros-dev-tools = "*"\n')
    assert main([str(path)]) == 0


def test_non_dependency_tables_ignored(tmp_path):
    path = write(tmp_path, "pixi.toml", '[tasks]\nros-lyrical-x = "echo"\n')
    assert main([str(path)]) == 0


def test_multiple_files(tmp_path, capsys):
    bad_a = write(tmp_path, "a/pixi.toml", '[dependencies]\nros-rolling-a = "*"\n')
    good = write(tmp_path, "b/pixi.toml", CLEAN)
    bad_c = write(tmp_path, "c/pixi.toml", '[dependencies]\nros-kilted-c = "*"\n')
    assert main([str(bad_a), str(good), str(bad_c)]) == 1
    out = capsys.readouterr().out.splitlines()
    assert out[:2] == [
        f"{bad_a}: ros-rolling-a -> ros2-a",
        f"{bad_c}: ros-kilted-c -> ros2-c",
    ]
    assert len(out) == 3


@pytest.mark.parametrize(
    "distro", ["humble", "iron", "jazzy", "kilted", "lyrical", "rolling"]
)
def test_every_distro_flagged(tmp_path, distro):
    path = write(tmp_path, "pixi.toml", f'[dependencies]\nros-{distro}-x = "*"\n')
    assert main([str(path)]) == 1
