# ============================================================
# Keil MDK Makefile - STM32F103C8 UWB Node
# 静默编译 + 下载 + 清理 (使用 mingw32-make)
# ============================================================

KEIL_PATH  ?= C:/Keil_v5/UV4
PROJECT    := BSP/uwb_node.uvprojx
LOG_DIR    := build_log
LOG_FILE   := $(LOG_DIR)/build.log

ifeq ($(OS),Windows_NT)
UV4        ?= $(KEIL_PATH)/UV4.exe
PROJECT_ARG = $(PROJECT)
LOG_FILE_ARG = $(LOG_FILE)
MKDIR_LOG  = if not exist "$(LOG_DIR)" mkdir "$(LOG_DIR)"
PRINT_LOG  = type "$(LOG_FILE)"
PRINT_BLANK = echo.
RM_DIR     = if exist "$(1)" rmdir /s /q "$(1)"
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
PRINT_LOG  = cat "$(LOG_FILE)"
PRINT_BLANK = printf '\n'
RM_DIR     = rm -rf "$(1)"
endif

# ---- 静默增量编译 ----
.PHONY: build
build:
	@echo [BUILD] 正在编译...
	@$(MKDIR_LOG)
	"$(UV4)" -j0 -b "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- 静默全量重编译 ----
.PHONY: rebuild
rebuild:
	@echo [REBUILD] 正在全量重编译...
	@$(MKDIR_LOG)
	"$(UV4)" -j0 -r "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- 清理编译产物 ----
.PHONY: clean
clean:
	@echo [CLEAN] 清理编译产物...
	@$(call RM_DIR,BSP/Objects)
	@$(call RM_DIR,BSP/Listings)
	@$(call RM_DIR,$(LOG_DIR))
	@echo 清理完成.

# ---- 静默下载（编译 + 烧录） ----
.PHONY: download flash
download flash:
	@echo [DOWNLOAD] 正在编译并下载...
	@$(MKDIR_LOG)
	"$(UV4)" -j0 -b -f "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)

# ---- 仅下载（不编译，直接烧录已有固件） ----
.PHONY: flash-only
flash-only:
	@echo [FLASH] 正在烧录...
	@$(MKDIR_LOG)
	"$(UV4)" -j0 -f "$(PROJECT_ARG)" -o "$(LOG_FILE_ARG)"
	@$(PRINT_BLANK)
	@$(PRINT_LOG)
