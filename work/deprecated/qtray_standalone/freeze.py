from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need
# fine tuning.
buildOptions = dict(packages = [],
                    includes = ['atexit','sys'],
                    excludes = ['collections.abc',
                                'ttk',
                                'tcl',
                                'tk85',
                                'tkinter',
                                'scipy',
                                'pandas',
                                'PySide',
                                'PyQt4.QtSql',
                                'PyQt4.QtNetwork',
                                'PyQt4.QtScript',
                                'PyQt4.QtWebKit4',
                                'numpy.core._dotblas', 
                                'numpy-atlas',
                                'numpy',
                                'PyQt5',
                                'win32',
                                'win32com',
                                'win32comext',
                                ])

import sys
base = 'Win32GUI' if sys.platform=='win32' else None

executables = [
    Executable('qlaunch.py', 
               base=base,
               icon="launch.ico")
]

setup(
    name='QLaunch2',
    version = '2.6.2',
    description = 'QLaunch.exe',
    options = dict(build_exe = buildOptions),
    executables = executables
)

