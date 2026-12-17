# Dancer CLI releases

This public, binary-only repository distributes signed standalone Dancer CLI releases without
requiring npm or GitHub credentials in agent environments.

The private source of truth is `happycatlabs/agent-platform`. Every release includes a manifest,
SHA-256 and byte-size bindings, and keyless Sigstore provenance tied to the exact reviewed source
commit and release workflow. This repository contains no source code or credentials.

Install the latest release:

```sh
curl -fsSL https://github.com/happycatlabs/dancer-cli-releases/releases/latest/download/install-dancer.sh | sh
export PATH="$HOME/.local/dancer/bin:$PATH"
dancer login
```

## Publish a staged release

The source workflow builds and verifies all four binaries on reviewed main.
With the publisher App configured it publishes directly. For a private-only run,
use a cloud session with source release read and public release write access.
From this repository run the following once, replacing X.Y.Z with the merged version.

```sh
bash stage.sh X.Y.Z
# Review and merge the generated locks/X.Y.Z.sha256 file by PR first.
gh workflow run release.yml -f version=X.Y.Z
```

The staging script compares downloads with the private GitHub release digests
and creates a draft. Compare the generated lock with the ten digests returned by
the source release API before merging the lock. Each fallback release needs a
fresh lock. The automatic App path performs its own direct digest comparison. Actions verifies the draft and publishes the tag and release
using its repository token. A matching v* tag push at main also finalizes a draft.
Inspect any existing draft before retrying. Only stage the original signed files.
