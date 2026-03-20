#!/bin/sh
# compile.sh — Template compile script.
# The actual script is generated dynamically by services/compiler.py
# based on the project's .ignorepy file.
#
# General flow:
#   1. Copy entire project to /output
#   2. For each .py NOT in .ignorepy: compile to .so, remove .py from /output
#   3. For each .py IN .ignorepy: keep .py in /output as-is
#
set -e

cd /project

pip install cython --quiet 2>/dev/null

mkdir -p /output
cp -r /project/. /output/

# Per-file compile commands are injected here by compiler.py
# Example:
#   python -c "from Cython.Build import cythonize; import setuptools; \
#     setuptools.setup(ext_modules=cythonize('module.py', language_level=3), \
#     script_args=['build_ext', '--inplace'])"
#   find /project -name 'module.cpython*.so' -exec cp {} /output/ \;
#   rm -f /output/module.py

echo '[info] Done.'
