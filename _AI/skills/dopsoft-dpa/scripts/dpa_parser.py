"""Chuyển API đọc tới nguồn chính; không duy trì parser riêng trong skill."""
import importlib.util
import sys
from pathlib import Path

SOURCE = Path(os.environ.get("OTL_MCP_DPA", r"F:/Project/112_Quanly/mcp-dpa")) / "dpa_parser.py"
if not SOURCE.is_file():
    raise FileNotFoundError("Không tìm thấy nguồn parser chính: %s" % SOURCE)
sys.path.insert(0, str(SOURCE.parent))
_spec = importlib.util.spec_from_file_location("_otl_dpa_parser", SOURCE)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
globals().update({key: value for key, value in vars(_module).items()
                  if not key.startswith("__")})