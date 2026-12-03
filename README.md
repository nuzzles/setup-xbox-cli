# Setup Xbox Developer CLI

Install Microsoft's [Xbox Developer CLI](https://github.com/xbox/cli) in a GitHub Actions job. Subsequent steps can run `xbox` from any working directory.

## Usage

```yaml
name: Xbox CLI
on: workflow_dispatch

jobs:
  xbox:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: nuzzles/setup-xbox-cli@v1
        id: xbox
        with:
          version: latest
      - run: xbox --version
```

| Input | Default | Usage |
| --- | --- | --- |
| `version` | `latest` | Use an upstream release tag such as `v0.6.1` or a version such as `0.6.1`. |
| `cache` | `'true'` | Set to `'false'` to download the archive on every run. The action verifies its SHA-256 digest on every install, including cache hits. |

Installation requires no Xbox credentials. Commands that access your developer account require separate [Xbox CLI authentication](https://github.com/xbox/cli).

## License

Licensed under either of

- Apache License, Version 2.0
   ([LICENSE-APACHE](LICENSE-APACHE) or <http://www.apache.org/licenses/LICENSE-2.0>)
- MIT license
   ([LICENSE-MIT](LICENSE-MIT) or <http://opensource.org/licenses/MIT>)

at your option

## Contribution

Unless you explicitly state otherwise, any contribution intentionally submitted
for inclusion in the work by you, as defined in the Apache-2.0 license, shall be
dual licensed as above, without any additional terms or conditions.
