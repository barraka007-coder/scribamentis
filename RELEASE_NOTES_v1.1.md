# Scribamentis v1.1.0 — Research foundation

Scribamentis v1.1.0 is a local-first research release for historical handwriting.

- Local image preparation, CLI and optional Codex MCP integration.
- Six upstream recognition model definitions with pinned revisions; no model weights are bundled.
- An experimental CPU TrOCR fine-tuning utility for the final decoder block, using user-supplied category A/B line data. It is not a general training framework.
- No private genealogical images, transcriptions, datasets or derived E_own/G_own weights are included.
- Czech and English documentation, including training usage, limitations, model distribution, dependency notices and a CycloneDX SBOM.
- Source code is licensed under MIT. The supplied logo, upstream models and datasets have separate terms.

## M1.4 internal benchmark

The selected internal E_own variant scored 31.17% CER, 80.41% WER and 15/56 exact samples versus 38.56% CER, 106.19% WER and 5/56 for the upstream baseline. This is a preliminary result on category B working references and a test set that had been used in earlier experiments. E_own and G_own are not included in this release. These measurements do not establish independent historical accuracy or a general accuracy guarantee.

The release is a research aid, not a validated autonomous genealogist. No GUI or automatic continual learning is included.

See [MODEL_DISTRIBUTION.md](MODEL_DISTRIBUTION.md) for pinned upstream model sources, sizes, declared licenses and tested availability.
