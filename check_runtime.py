#!/usr/bin/env python3
"""Passive v0.3.11 topology/echo report; never publishes CAN."""
import argparse
from pathlib import Path
import sys

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--seconds',type=int,default=8,choices=range(3,61))
a=p.parse_args()
sys.path.insert(0,str(Path(__file__).resolve().parent/'tools'))
from live_check import observe
observe(Path('/data/openpilot'),a.seconds,12672,firmware_revision=11)
