@echo off
cd /d "%~dp0..\frontend"
call pnpm dev --host 127.0.0.1
