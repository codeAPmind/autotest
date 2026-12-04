# -*- encoding=utf8 -*-
"""Dev package: enter Smooth, Preview, then Apply.

Preconditions:
  Same process page as the simplify case (MeshSmoothBtn visible).
  Run after simplify if chaining the three cases. Apply returns to that page.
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
    run_plane_tool(poco, "MeshSmoothBtn", "SmoothPlane")


if __name__ == "__main__":
    main()
