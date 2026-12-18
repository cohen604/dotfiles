# Private projects

Keep existing GitHub remotes. For local-only projects, use a bare repo
on the desktop and a separate checkout per machine. Only committed history travels.
For Git LFS, keep a separate LFS server or wait for Forgejo.

## First project

On the PC, run `just install private-git`. Restrict SSH to your LAN and
start it with `sudo systemctl enable --now sshd.service`. Use your normal
account and SSH key. In the Mac's `~/.ssh/config`, use the PC's LAN name
or DHCP address and your Linux username.

```sshconfig
Host desktop
    HostName pc.lan
    User your-linux-user
```

Compare the fingerprint shown by `ssh desktop` with the PC's
`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` before trusting it.

Replace `example` and `main` with the project and its current branch
(`git branch --show-current`). Run from the dotfiles checkout on the PC.

```sh
just private-repo example main
```

On the Mac, check the history and tracked files before sharing.
Keep `.env` and generated files local.

```sh
cd ~/dev/example
git remote add home desktop:git/example.git && git push -u home HEAD
```

On the PC, clone into a new directory.

```sh
git clone --no-local --origin home ~/git/example.git ~/dev/example
```

## Switching machines

Commit locally, then `git push home HEAD` when connected. On the other
machine, run `git pull --ff-only` on the same branch. If branches diverge, inspect
`git log --oneline --left-right HEAD...@{upstream}` and reconcile both sides.
`just projects` uses the last fetch and lists top-level checkouts only.

Before travelling, build on both machines. Initialize any submodules and
fetch any Git LFS content. Cache dependencies on each machine separately.

| Project | While connected | Offline check |
| --- | --- | --- |
| Rust | `cargo fetch --locked` | `cargo test --locked --offline` |
| pnpm | `pnpm install --frozen-lockfile` | `pnpm install --offline --frozen-lockfile` |
| uv | `uv sync --locked` | `uv sync --locked --offline` |

## Later, move to Forgejo

Use an unprivileged Debian LXC on Proxmox with DHCP. Follow the
[Forgejo install guide](https://forgejo.org/docs/latest/admin/installation/binary/)
with SQLite. Restrict access to the LAN, create your admin, disable open
registration and add both SSH public keys. Create an empty **private**
repository without an initial commit.

Push all wanted branches and tags from both checkouts to `home` first.
Pause pushes during the move. From the PC's bare repo, use the SSH URL
shown by Forgejo.

```sh
cd ~/git/example.git
git remote add forgejo git@forgejo:owner/example.git
git remote get-url forgejo
```

Confirm the URL matches your private project, then run the following.

```sh
git push forgejo --all
git push forgejo --tags
git ls-remote --refs --heads --tags .
git ls-remote --refs --heads --tags forgejo
```

Compare the refs and set the correct default branch in Forgejo. For LFS,
run `git lfs push --all git@forgejo:owner/example.git` from the original
checkout with all LFS objects. Verify a fresh clone, including submodules and LFS.

In each checkout, run `git remote set-url home git@forgejo:owner/example.git`
and `git fetch home`. Keep the old bare repo until both checkouts work.
