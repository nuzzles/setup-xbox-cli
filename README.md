# Setup Xbox Developer CLI

Install Microsoft's [Xbox Developer CLI](https://github.com/xbox/cli) in a GitHub Actions job. Subsequent steps can run `xbox` from any working directory.

```yaml
jobs:
  xbox:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: nuzzles/setup-xbox-cli@v1
        id: xbox
        with:
          version: v0.6.1
      - run: xbox --version
```

Omit `version` to install the latest stable upstream release. The action accepts versions with or without a leading `v` and returns the resolved tag in `steps.xbox.outputs.version`.

The action supports GitHub-hosted Linux x64, Windows x64, and macOS Intel and Apple Silicon runners. It checks the ZIP against the SHA-256 digest in the upstream GitHub release metadata on every install, including cache hits. Set `cache: 'false'` to skip the Actions archive cache.

Installation requires no Xbox credentials. Commands that access your developer account require separate [Xbox CLI authentication](https://github.com/xbox/cli).

## License

Licensed under either of

- Apache License, Version 2.0
   ([LICENSE-APACHE](LICENSE-APACHE) or <http://www.apache.org/licenses/LICENSE-2.0>)
- MIT license
   ([LICENSE-MIT](LICENSE-MIT) or <http://opensource.org/licenses/MIT>)

at your option
