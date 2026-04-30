## config
make: workplace/makefile
library: D://Library
标准库: D:\Library\STSWF1
HAL库: D:\Library\STM32CubeF1
CMSIS: D:\Packs\ARM\CMSIS\5.8.0
标准库的核心: D:\Packs\Keil\STM32F1xx_DFP\2.3.0\Device\Include

## quickstart
make build  ##编译
make rebuild  ##重编译
make download flash ##编译后下载
make flash-only ##仅下载

日志 ./workplace/build_log/build.log

## 文件配置
修改项目.uvprojx xml的Project → Targets → Target --> GROUPS字段

## C的宏定义和包含路径
Project → Targets → Target → TargetOption → TargetArmAds → Cads → VariousControls → Define
Project → Targets → Target → TargetOption → TargetArmAds → Cads --> VariousControls  --> IncludePath

## Vscode 进行keil代码的审查
keil的库主要是CMSIS （Cortex Microcontroller Software Interface Standard）+ DFP + 标准库/HAL库 + 三方库 + 自己逻辑

## 关于编译
目前使用的是keil编译，选择ARM.
后续为了自动化，可能会转向 gcc-arm-none-eabi 交叉编译

## 关于分支
暂基于 ( HAL库 | 标准库 ) X RTOS进行开发
目前先要使vscode 可以识别到库函数
