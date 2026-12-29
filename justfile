set positional-arguments

default:
    @just --list

# Preview packages and links.
plan profile *groups:
    @python3 scripts/profile.py plan --profile "$@"

# Check for conflicts without linking files.
check-stow profile *groups:
    @python3 scripts/profile.py check-stow --profile "$@"

# Install and link the selected groups.
bootstrap +groups:
    @python3 scripts/profile.py bootstrap "$@"

# Check packages and links without changing them.
doctor *groups:
    @python3 scripts/profile.py doctor "$@"

# Fast-forward this checkout and check the selected groups.
update *groups:
    @git pull --ff-only
    @python3 scripts/profile.py doctor "$@"

# Install packages on this host.
install +groups:
    @python3 scripts/profile.py install "$@"

# Link configs on this host.
stow +groups:
    @python3 scripts/profile.py stow "$@"

# Test with temporary home directories.
test:
    @python3 -B -m unittest discover -s tests

# Check the ultrawide's refresh rate, color depth and VRR status.
display:
    @python3 -B scripts/display.py

# Create an empty, private bare repository on the desktop.
private-repo name branch:
    @bash scripts/private-repo.sh "$@"

# Show branch and working tree status using the last fetch.
projects root=(env("HOME") / "dev"):
    @bash scripts/projects.sh "$1"
