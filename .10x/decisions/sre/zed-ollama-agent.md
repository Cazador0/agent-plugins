# SRE Health Checks & Memory Monitoring

- **System Resources**:
  - Local model disk allocation: ~26 GB total used out of 66 GB available.
  - VRAM offloading: Metal dynamically pages model weights into Apple Silicon unified memory.
  - Quick health probe:
    `curl -s http://localhost:11434/api/tags | grep -q "qwen3.5:9b" && echo "HEALTHY"`
