set positional-arguments

default:
    @just --list

# Preview packages and links.
plan profile *groups:
    @python3 scripts/profile.py plan --profile "$@"

# Check for conflicts without linking files.
check-stow profile *groups:
    @python3 scripts/profile.py check-stow --profile "$@"

# Install packages on this host.
install +groups:
    @python3 scripts/profile.py install "$@"

# Link configs on this host.
stow +groups:
    @python3 scripts/profile.py stow "$@"

# Test with temporary home directories.
test:
    @python3 -B -m unittest discover -s tests
