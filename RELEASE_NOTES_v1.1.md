# Scribamentis v1.1.0 — Research foundation

**Draft release description — publish only after final verification.**

The v1.1 source export provides the local inference workflow and documents aggregate results from internal M1.4 experiments. It does not include training scripts, private training data or adapted weights.

- Corrected TrOCR training loss alignment and reproducible checkpoint evaluation.
- Selected experimental Kurrent Early model: E_own; alternative G_own and original baseline retained in the intended configuration.
- Internal test CER improved from 38.56% to 31.17%; exact matches increased from 5 to 15 of 56 samples.
- Local image preparation, CLI and optional Codex MCP integration.
- English and Czech documentation.

The benchmark is preliminary, with category B references and a previously used test set. This version is a research aid, not a validated autonomous genealogist. No GUI or automatic continual learning is promised.

Consult [MODEL_DISTRIBUTION.md](MODEL_DISTRIBUTION.md) for pinned upstream model sources, sizes, declared licenses and tested availability. The export contains no model weights; adapted weights with unresolved distribution rights are excluded.
