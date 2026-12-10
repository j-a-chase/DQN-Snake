################################################################################
# Author: James A. Chase
# Date: 2026-12-08
# File: test.py
# Description: 
################################################################################

# imports
import pytest
from coverage import Coverage
from pathlib import Path

cov = None
if __name__ == "__main__":
    import sys
    ROOT = Path(__file__).resolve().parents[1]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    cov = Coverage(
        data_file=None,
        source=["src/core", "src/ai"],
        branch=True
    )
    cov.exclude("if __name__ == .__main__.:")
    cov.start()
    
    pytest.main([
        "-q", "--tb=long", "-ra", "src/test/"
    ])

    cov.stop()
    cov.save()
    cov.report(show_missing=True, omit=[
        "src/**/__init__.py"
    ])
