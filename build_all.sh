#!/bin/sh
# index.html + proof.html = with OpenRouter. compare.html + compare-proof.html = without it.
cd "$(dirname "$0")" && python3 make_slides.py && python3 build.py && python3 make_slides.py no-or && python3 build.py compare && python3 build.py compare-proof
