# Packages from the old chat's lanes

Each READY package is kept here as `git format-patch` output in pkgs/<lane>/, with a READY.md naming:
- its base commit, usually cosmic d027a44 (the dv5b train, on GitHub since main 25f97a2);
- its tests and its ci.sh result.

To apply one, run `git am` in a worktree of that base. V2-INT integrates these in the old chat; the copies here exist so nothing is lost if the old workspace goes quiet. A package that has been merged gets a MERGED line in its READY.md.
