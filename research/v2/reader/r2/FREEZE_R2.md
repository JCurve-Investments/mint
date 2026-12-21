# V2-R2 freeze, written before any V2-R2 reader answer or auditor label existed

- prompt_r2.md SHA-256 5eb7b3a72577deeeb986e673a620b7be1b1850bd260dbac8fa2654b632b7338c
- guide_r2.md  SHA-256 fd58349ee1b4cf10a5c1b7759a276315d575065af2a65f0bca1aac6f9a9154d9
- reader_r2.py SHA-256 df62231b063009b78ddc8528c29e2d15f8c9f41c4536392b0ee21f5e2fbba144
- Inputs built by r2/build_r2.py from snapshot 5c33b9d16: 121 fresh test headlines, 410 reader inputs (PR-1).
- No format check was run on V2-R2 (the V2-R1 output format is unchanged and validated by reader.validate).

## Auditor labels frozen (before any reader answer was scored)
- A1, A2: two fresh auditor instances, all 121 fresh-pool test headlines, blind to each other and to the reader.
- A3: third fresh instance on the 12 headlines where A1 and A2 differed on any of event type, novelty, channel, sign.
- Consensus per field by majority; all-three-differ exclusions: sign 1, others 0.
- Raw A1/A2 agreement: event type 97.5%, novelty 100%, channel 92.6%, sign 96.7%.
- sha256 auditor_labels.csv 246b2a8f79d423f9ba191877f826b827c20c5b44fb2bc84dcae59d3d2c5c3267
- sha256 A1.jsonl 10560abd7245776de106bc7b182c5b66e4ec05a89fe0839cc5a116cffcdfe2fd
- sha256 A2.jsonl f626e2ab2cc95f981170d2e598fa7a2621cc914946b23e036770a1f67132467e
- sha256 A3.jsonl a40e24d83eeca95d6774404e028e32e5812d6000b403a3ad637e570301c8af43
