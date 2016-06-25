from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need
# fine tuning.
buildOptions = dict(packages = [],
                    includes = ['atexit','sys'],
                    excludes = ['collections.abc',
                                'ttk',
                                'tcl',
                                'tkinter',
                                'scipy'])

import sys
base = 'Win32GUI' if sys.platform=='win32' else None

executables = [
    Executable('qtray.py', base=base),
    Executable('launcher.py', base=base),
]

setup(
    name='QTray',
    version = '2.6.2',
    description = 'Qtray.exe',
    options = dict(build_exe = buildOptions),
    executables = executables
)

