chcp 65001
@echo off

REM 激活 venv（若存在）
IF EXIST venv (
    echo venv 目录已存在，激活虚拟环境
    call .\venv\Scripts\activate.bat
) ELSE (
    echo venv 不存在，使用系统 Python
)

REM 一键批量发布 content_dir 下所有 .md 到 CSDN
python.exe publish_csdn_all.py %*

REM 双击运行时保留窗口以便查看结果
IF /i "%comspec% /c %~0 " equ "%cmdcmdline:"=%" (
    pause
)
