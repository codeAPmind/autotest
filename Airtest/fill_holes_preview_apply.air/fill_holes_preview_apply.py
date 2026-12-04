# -*- encoding=utf8 -*-
"""Dev package: enter Fill Holes (auto), Preview, then Apply.

Preconditions:
  Same process page (FillHolesBtn visible). Run after smooth if chaining.
  Waits for the auto page (PointDistInput) before Preview.
  Apply commits the fill and returns to the tool page.
"""
import os
import sys

from airtest.core.api import *
from poco.drivers.unity3d import UnityPoco

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from mesh_tool_common import POCO_ADDR, run_fill_holes

auto_setup(__file__)


def main():
    poco = UnityPoco(POCO_ADDR, device=device())
    run_fill_holes(poco)


if __name__ == "__main__":
    main()
