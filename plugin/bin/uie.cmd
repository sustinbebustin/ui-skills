@echo off
rem uie launcher for Windows shells without sh: same order as bin/uie, never downloads anything.
setlocal
if defined UIE_BIN if exist "%UIE_BIN%" ( "%UIE_BIN%" %* & exit /b %ERRORLEVEL% )
if not defined UIE_HOME set "UIE_HOME=%USERPROFILE%\.uie"
if exist "%UIE_HOME%\bin\uie.exe" ( "%UIE_HOME%\bin\uie.exe" %* & exit /b %ERRORLEVEL% )
if exist "%~dp0..\..\engine\target\release\uie.exe" ( "%~dp0..\..\engine\target\release\uie.exe" %* & exit /b %ERRORLEVEL% )
if /i "%~1"=="hook" exit /b 0
echo uie: the design engine is not installed, so this command did not run. Nothing was changed. 1>&2
echo Build it with: cargo build --release -p uie --manifest-path engine\Cargo.toml 1>&2
echo then copy engine\target\release\uie.exe to %%USERPROFILE%%\.uie\bin\uie.exe, or set UIE_BIN. 1>&2
exit /b 127
