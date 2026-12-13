# CortexMux Images 1.2

CortexMux Images is an optional macOS desktop client. It has its own app
bundle and version in [Info.plist](macOS/Info.plist). Build it separately
from the Python distributions. Rebuilding the app leaves the running
server, CLI and model installations unchanged.

## Requirements

- macOS with Xcode Command Line Tools for compilation.
- The [CortexMux CLI](../../README.md) installed with uv in its default
  tool directory. The app uses `~/.local/share/uv/tools/cortexmux/bin/python`
  to run the bundled Python helpers with httpx and the shared token loader.
- [CortexMux Server](../../docs/server.md) 1.4.0 with contract v2 and
  [MFLUX enabled](../../docs/mflux.md), reachable on 127.0.0.1 port 18787.
  For a remote Studio, start the SSH tunnel first. The default private
  token file is `~/Library/Application Support/cortexmux/server.token`.

## Build and run

From the repository root on the client Mac, run

```sh
cortexmux remote status
cortexmux remote models
./tools/cortexmux-images/build.sh
open "tools/cortexmux-images/build/CortexMux Images.app"
```

The build is signed locally for testing. To install, quit the previous
version after saving any images and copy the app into ~/Applications.
The build script never overwrites that installed copy.

## Use

Enter a description and choose **Générer directement**. For editing, import
a still PNG, JPEG or HEIC file, describe the change and choose **Retoucher
directement**. The client adjusts orientation and reduces the reference
to at most 1216 pixels per side. Compare the original with the result and
save the PNG to a separate file.

For prompt assistance choose a model and one to five suggestions, then
click **Proposer**. Select a suggestion, adjust the text and press ⌘ Return
to render it. The assistant receives only text. Reference pixels are sent
to the image endpoint only when you request an edit.

The model list comes from the authenticated Studio catalog. If the
`gemma-uncensored` alias is configured it is selected initially. Use ↻ to
refresh. The tool does not install models or modify the catalog.

Run offline helper tests from the repository root with
`.venv/bin/pytest -q tools/cortexmux-images/macOS/test_helpers.py`.
