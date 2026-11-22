# DBA Decision: Local Disk Footprint & Vector Storage Alignment

- **Local Weight Volume**:
  - `d1:3b`: ~3.47 GB
  - `qwen3.5:9b`: ~6.10 GB
  - `gemma4:12b`: ~7.47 GB
  - `nimble-v3:9b`: ~8.87 GB
  - Total local allocation: ~26 GB, well within available disk capacity (66 GB free volume).
- **Vector DB Recommendation**: For future semantic indexing and RAG integrations, deploy Qdrant (Rust-native, low footprint) or embedded Chroma/LanceDB.
