@echo off
rem Drop a folder here. What has to be uploaded goes in the folder "fast-dl" inside of it.
python "%~dp0fastdl.py" pack %*
pause
