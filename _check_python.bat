@echo off
where python
echo ---
python --version
echo ---
python -c "import sys; print(sys.executable)"
