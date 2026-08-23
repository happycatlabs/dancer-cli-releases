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
