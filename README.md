# gremlin-lints

Shared pre-commit hooks for Greenroom Robotics repositories.

## no-ros-distro-pixi-deps

Fails when a `pixi.toml` declares a dependency named `ros-<distro>-<pkg>`
(humble, iron, jazzy, kilted, lyrical, rolling) and prints the distro-less
replacement, e.g. `ros-lyrical-rclcpp -> ros2-rclcpp`.

```yaml
- repo: https://github.com/greenroom-robotics/gremlin-lints
  rev: v0.1.0
  hooks:
    - id: no-ros-distro-pixi-deps
```
