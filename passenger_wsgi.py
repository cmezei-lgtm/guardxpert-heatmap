import sys
import os

# Add vendored packages
vendor_path = os.path.join(os.path.dirname(__file__), "vendor")
if vendor_path not in sys.path:
    sys.path.insert(0, vendor_path)

# Add app directory
sys.path.insert(0, os.path.dirname(__file__))

from editor import app as application
