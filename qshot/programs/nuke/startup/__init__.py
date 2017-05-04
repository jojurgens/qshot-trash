"""
The Qvisten Nuke folder contains two files that are executed on startup -
init.py and menu.py (executed after the corresponding default menu.py has
executed).

Custom menus are added by menu.py while any other custom startup stuff is
done by init.py.

In order for Nuke to run the scripts in this folder, the NUKE_PATH
environment variable must be set to the apps.nuke folder. The default is
"S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke".
"""