import PyInstaller.__main__
PyInstaller.__main__.run(["--noconfirm","--onefile","--console","--name","clean_c_drive","--runtime-hook","_rt_hook.py","clean_c_drive.py"])
