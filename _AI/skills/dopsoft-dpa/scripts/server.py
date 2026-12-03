"""Chuyển MCP tới nguồn chính; tránh chạy bản sao cũ đi kèm skill."""
import os
import runpy
import sys
from pathlib import Path

SOURCE = Path(os.environ.get("OTL_MCP_DPA", r"F:/Project/112_Quanly/mcp-dpa")) / "server.py"
if not SOURCE.is_file():
    raise FileNotFoundError("Không tìm thấy nguồn MCP chính: %s" % SOURCE)
sys.path.insert(0, str(SOURCE.parent))
if __name__ == "__main__":
    runpy.run_path(str(SOURCE), run_name="__main__")