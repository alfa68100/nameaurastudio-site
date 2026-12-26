#!/usr/bin/env python3
"""TikTok gorevinin kisayolu: gunluk.py tt  (Instagram'daki gunun videosunun aynisi). --bitti ID de calisir."""
import os, subprocess, sys
sys.exit(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "gunluk.py"), "tt", *sys.argv[1:]]).returncode)
