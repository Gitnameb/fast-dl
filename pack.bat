@echo off
rem Drop folders or files here to compress them, next to the original ones.
python "%~dp0fastdl.py" pack %*
pause
