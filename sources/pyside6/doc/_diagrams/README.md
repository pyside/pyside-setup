# Documentation diagrams

Diagram sources are written in [Mermaid](https://mermaid.js.org/) (`*.mmd`).
Rendered PNGs are stored in the parent directory (`sources/pyside6/doc/`)
and referenced from the `.rst` files.

| Source          | Output         | Used in               |
|-----------------|----------------|-----------------------|
| `packages.mmd`  | `../packages.png` | `package_details.rst` |

## Regenerating the images

Install mermaid-cli once (needs Node.js):

    npm install -g @mermaid-js/mermaid-cli

Then, from this directory:

    ./render.sh              # render all diagrams
    ./render.sh packages     # render a single diagram

Without a global install the script falls back to `npx @mermaid-js/mermaid-cli`.
Styling shared by all diagrams lives in `config.json`. Commit both the `.mmd`
source and the regenerated `.png`.
