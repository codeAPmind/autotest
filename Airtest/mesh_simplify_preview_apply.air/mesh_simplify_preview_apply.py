# -*- encoding=utf8 -*-
"""Dev package: enter Simplify, Preview, then Apply.

Preconditions:
  CrealityScan Dev build with USE_POCO_SDK, Poco 127.0.0.1:5001.
  Process page is open and a mesh is selected (MeshSimplifyBtn visible).
  Apply commits the simplify and returns to that page.
"""
import os
import sys

from airtest.core.api import *
from poco.drivers.unity3d import UnityPoco

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from mesh_tool_common import POCO_ADDR, run_plane_tool

auto_setup(__file__)


def main():
    poco = UnityPoco(POCO_ADDR, device=device())
    run_plane_tool(poco, "MeshSimplifyBtn", "SimplifyPlane")


if __name__ == "__main__":
    main()
