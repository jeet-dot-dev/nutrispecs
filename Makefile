ifeq ($(OS),Windows_NT)
BACKEND_PYTHON := .venv/Scripts/python.exe
else
BACKEND_PYTHON := .venv/bin/python
endif

.PHONY: dev
dev:
	@cd backend && "$(BACKEND_PYTHON)" -m uvicorn app.main:app --reload --port 8000
