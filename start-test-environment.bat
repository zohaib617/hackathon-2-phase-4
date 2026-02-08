@echo off
echo Starting TodoApp Chatbot Testing Environment...
echo.

echo 1. Starting Backend Server...
start cmd /k "cd /d D:\my-working-files\E\phase3\TodoApp\backend && python -m src.main"

timeout /t 3 /nobreak >nul

echo 2. Starting Frontend Server...
start cmd /k "cd /d D:\my-working-files\E\phase3\TodoApp\frontend && npm run dev"

echo.
echo Servers started!
echo - Backend: http://localhost:8000
echo - Frontend: http://localhost:3000
echo.
echo Please ensure MCP server is also running separately.
echo Open your browser to http://localhost:3000 to begin testing.