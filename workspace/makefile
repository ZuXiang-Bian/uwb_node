# ============================================================
# Keil MDK Makefile - STM32F103C8 UWB Node
# Silent build + download + clean with mingw32-make
# ============================================================
KEIL_PATH  ?= C:/Keil_v5/UV4
PYTHON     ?= python
FROMELF    ?= $(KEIL_PATH)/../ARM/ARMCLANG/bin/fromelf.exe
PROJECT    := BSP/uwb_node.uvprojx
LOG_DIR    := build_log
LOG_FILE   := $(LOG_DIR)/build.log
MEMORY_LOG_DIR := memory_log
MEMORY_SCRIPT := tools/record_memory_usage.py

ifeq ($(OS),Windows_NT)
SHELL      := cmd.exe
.SHELLFLAGS := /C
UV4        ?= $(KEIL_PATH)/UV4.exe
PROJECT_ARG = $(subst /,\,$(CURDIR)/$(PROJECT))
LOG_FILE_ARG = $(subst /,\,$(CURDIR)/$(LOG_FILE))
LOG_FILE_CMD = $(subst /,\,$(LOG_FILE))
PROJECT_CMD = $(subst /,\,$(PROJECT))
MEMORY_LOG_DIR_CMD = $(subst /,\,$(MEMORY_LOG_DIR))
MEMORY_SCRIPT_CMD = $(subst /,\,$(MEMORY_SCRIPT))
FROMELF_CMD = $(subst /,\,$(FROMELF))
MKDIR_LOG  = if not exist "$(LOG_DIR)" mkdir "$(LOG_DIR)"
DEL_LOG    = if exist "$(LOG_FILE_CMD)" del /q "$(LOG_FILE_CMD)"
RUN_BUILD  = "$(UV4)" -j0 $(1) "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)" & findstr /C:"- 0 Error(s)" "$(LOG_FILE_CMD)" >nul
RECORD_MEMORY = "$(PYTHON)" "$(MEMORY_SCRIPT_CMD)" --build-log "$(LOG_FILE_CMD)" --project "$(PROJECT_CMD)" --output-dir "$(MEMORY_LOG_DIR_CMD)" --fromelf "$(FROMELF_CMD)"
PRINT_LOG  = type "$(LOG_FILE_CMD)"
PRINT_BLANK = echo.
RM_DIR     = if exist "$(subst /,\,$(1))" rmdir /s /q "$(subst /,\,$(1))"
else
UV4        ?= /mnt/c/Keil_v5/UV4/UV4.exe
ifneq ($(shell command -v wslpath 2>/dev/null),)
PROJECT_ARG = $(shell wslpath -w '$(abspath $(PROJECT))')
LOG_FILE_ARG = $(shell wslpath -w '$(abspath $(LOG_FILE))')
else
PROJECT_ARG = $(PROJECT)
LOG_FILE_ARG = $(LOG_FILE)
endif
MKDIR_LOG  = mkdir -p "$(LOG_DIR)"
DEL_LOG    = rm -f "$(LOG_FILE)"
RUN_BUILD  = "$(UV4)" -j0 $(1) "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"; grep -q -- "- 0 Error(s)" "$(LOG_FILE)"
RECORD_MEMORY = "$(PYTHON)" "$(MEMORY_SCRIPT)" --build-log "$(LOG_FILE)" --project "$(PROJECT)" --output-dir "$(MEMORY_LOG_DIR)" --fromelf "$(FROMELF)"
PRINT_LOG  = cat "$(LOG_FILE)"
PRINT_BLANK = printf '\n'
RM_DIR     = rm -rf "$(1)"
endif

# ---- Silent incremental build ----
.PHONY: build
build:
	@echo [BUILD] Building...
	@$(MKDIR_LOG)
	@$(DEL_LOG)
	@$(call RUN_BUILD,-b)
	@$(RECORD_MEMORY)
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- Silent full rebuild ----
.PHONY: rebuild
rebuild:
	@echo [REBUILD] Rebuilding...
	@$(MKDIR_LOG)
	@$(DEL_LOG)
	@$(call RUN_BUILD,-r)
	@$(RECORD_MEMORY)
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- Clean build outputs ----
.PHONY: clean
clean:
	@echo [CLEAN] Cleaning...
	@$(call RM_DIR,BSP/Objects)
	@$(call RM_DIR,BSP/Listings)
	@$(call RM_DIR,$(LOG_DIR))
	@echo Clean done.

# ---- Build and flash ----
.PHONY: download flash
download flash:
	@echo [DOWNLOAD] Building and flashing...
	@$(MKDIR_LOG)
	@$(DEL_LOG)
	@$(call RUN_BUILD,-b)
	@$(RECORD_MEMORY)
	"$(UV4)" -j0 -f "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- Flash existing firmware only ----
.PHONY: flash-only
flash-only:
	@echo [FLASH] Flashing...
	@$(MKDIR_LOG)
	"$(UV4)" -j0 -f "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)
