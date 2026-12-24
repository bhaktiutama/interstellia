@echo off
rem Pasang pengaya layar TV (Godot CEF 2.2.1, lisensi MIT) supaya YouTube tampil di TV rumah dan apartemen.
rem Berkasnya tidak ikut git karena terlalu besar. Cukup dijalankan sekali; tutup Godot dulu.
rem Pakai: klik dua kali, atau  pasang_tv.bat "C:\jalur\Godot_v4.8-stable_win64.exe"
setlocal
cd /d "%~dp0"
set VER=2.2.1
set ALAMAT=https://github.com/dsh0416/godot-cef/releases/download/v%VER%/godot_cef-store-v%VER%.zip
set SHA=139befdfd19e778cc3ad855b5453a0f51ee6c81c74aedae080f444d7f8ea963d
set KERJA=%TEMP%\interstellia_tv
set TUJUAN=%~dp0godot\addons\godot_cef

if exist "%TUJUAN%\godot_cef_bootstrap.gdextension" goto runtime
if not exist "%KERJA%" mkdir "%KERJA%"
echo [1/3] Mengunduh pengaya, 52 MB...
curl -L --fail -o "%KERJA%\cef.zip" "%ALAMAT%" || goto gagal
certutil -hashfile "%KERJA%\cef.zip" SHA256 | findstr /i "%SHA%" >nul || (echo Berkas unduhan tidak cocok, dibatalkan. & goto gagal)
echo [2/3] Menyalin ke game\godot\addons...
tar -xf "%KERJA%\cef.zip" -C "%KERJA%" || goto gagal
if not exist "%~dp0godot\addons" mkdir "%~dp0godot\addons"
xcopy /e /i /q /y "%KERJA%\dist\addons\godot_cef" "%TUJUAN%" >nul || goto gagal

:runtime
set GODOT=%~1
if "%GODOT%"=="" (
  echo.
  echo Seret berkas Godot 4.8 .exe ke jendela ini lalu tekan Enter.
  set /p GODOT="Godot: "
)
set GODOT=%GODOT:"=%
if not exist "%GODOT%" (echo Godot tidak ditemukan: %GODOT% & goto gagal)
echo [3/3] Mengunduh mesin peramban Chromium lewat pengaya, beberapa ratus MB. Tunggu sampai selesai...
"%GODOT%" --headless --path "%~dp0godot" --import >nul 2>&1
"%GODOT%" --headless --editor --path "%~dp0godot" -- --godot-cef-install=host || goto gagal
echo.
echo Selesai. Buka Godot seperti biasa, lalu nyalakan TV di rumah sampai saluran YouTube.
pause
exit /b 0

:gagal
echo.
echo Pemasangan belum berhasil. Game tetap jalan, video YouTube akan dibuka di peramban PC.
pause
exit /b 1
