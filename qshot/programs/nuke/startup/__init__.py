"""
The Qvisten Nuke folder contains two files that are executed on startup -
init.py (executed *after* the default module in Nuke/plugins/init.py has
executed) and menu.py (executed after the corresponding default menu.py has
executed).

Custom menus are added by menu.py while any other custom startup stuff is
done by init.py.

Note that unlike the previous implementation used on Knerten 3, this does
not override the default Nuke init and menu scripts, so it should be safe to
use with both 6.0.5 and 6.3.

In order for Nuke to run the scripts in this folder, the NUKE_PATH
environment variable must be set to the apps.nuke folder. The default is
"S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke" NOT IMPLEMNTED, USE BETA.

For backwards compatibility, the old Nuke script dir, "S:/scripts/rkScripts/rkScripts/nuke",
is still supported.
"""