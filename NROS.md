# nano-ros port of ros2/geometry2

This repository is a fork of [ros2/geometry2](https://github.com/ros2/geometry2), carrying
the nano-ros port of `tf2`, `tf2_geometry_msgs` and `tf2_eigen` (nano-ros RFC-0156 and RFC-0157).

- **`nros/humble`** (the default branch) is the patch line: upstream's tree at
  release `0.25.24`, plus nano-ros's changes as individual commits.
  `git diff 0.25.24..nros/humble` is exactly the port.
- **Upstream's branches** are kept as upstream has them and are never committed to.
- **Tags** are `<upstream-version>-nros.<n>`, e.g. `0.25.24-nros.1`. nano-ros pins one
  of them.

Each ported package has an `UPSTREAM.toml` beside its `package.xml`, naming every
ported header as CARRIED (upstream's, byte for byte, hash recorded) or AUTHORED
(nano-ros's, at upstream's path, with a note saying what it keeps and what it leaves
out). A ported package's `include/` holds only those headers: an upstream header the
port does not carry is removed from this branch, so it cannot be reached from a
consumer's include path (upstream's full tree stays on its tags for diffing).
Every package that is not ported (`tf2_ros` until it is, `tf2_py`, `test_tf2` and the rest) has a `COLCON_IGNORE`, so `vcs import` plus `colcon build` builds only what nano-ros supports.

The audience is nano-ros users. The packages build with colcon, rosup or plain CMake
(`find_package(<pkg>)`, target `<pkg>::<pkg>`), but a ROS user not on nano-ros is not a
supported consumer.

## CI

`.github/workflows/nros.yml`, one required check (`nros`):

- **manifest:** carried headers are upstream's, each package's `include/` holds and
  installs exactly its manifest's headers (`scripts/nros/check-port.py`);
- **port:** each package's runtime test against the port, with g++ and clang++;
- **install:** a plain CMake consumer finds the installed package;
- **freestanding:** each package parses `-ffreestanding`, and `-nostdinc++` against
  nano-ros's minimal libc++ shims (read from a pinned nano-ros commit);
- **parity:** the same runtime test, unchanged, against ROS Humble's own package.

## Contributing

A change to the port is a pull request against `nros/humble`. A fix meant for
upstream is a separate topic branch from upstream's branch, opened against upstream;
it need not match the patch commit, and the patch line does not wait for it.
