import os
import sys

_STUDIO = False

STUDIO_SCRIPTDIR = ''
STUDIO_DEV_SCRIPTDIR = r'S:\pipeline\qscripts\studio\studio-dev'
for p in (r'S:\pipeline\qscripts\studio\studio-master',
          r'C:\Users\Jo\QVISTENSCRIPTS\studio\studio-master'):
	if os.path.exists(p):
		STUDIO_SCRIPTDIR = p
		break

try:
	import qshot
	import qshot.icons2 as qicons
except:
	# todo: get rid of silly Qshot dependency
	sys.path.append(Template.QSHOT)

QBOOT_PATH   = os.path.normpath(STUDIO_SCRIPTDIR + '/qboot.pyw')
NUKE_10_BAT  = r'S:\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE_10.bat'
NUKE_BAT     = r'S:\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'
NUKE_DEV_BAT = r'S:\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE-dev.bat'
QSTART_NUKE  = r'c:\python27\python.exe S:\pipeline\qscripts\studio\studio-dev\qstart_command.py'

MAYA_LAUNCHSCRIPT_FOLDER        = os.path.normpath(STUDIO_SCRIPTDIR     + '/launchers')
MAYA_DEV_LAUNCHSCRIPT_FOLDER    = os.path.normpath(STUDIO_DEV_SCRIPTDIR + '/launchers')
HOUDINI_LAUNCHSCRIPT_FOLDER     = os.path.normpath(STUDIO_SCRIPTDIR     + '/launchers/houdini')
HOUDINI_DEV_LAUNCHSCRIPT_FOLDER = os.path.normpath(STUDIO_DEV_SCRIPTDIR + '/launchers/houdini')

DEFAULT_MAYA_BAT    = MAYA_LAUNCHSCRIPT_FOLDER + '\\knutsen2.bat'
DEFAULT_MAYA_DEV_BAT= MAYA_DEV_LAUNCHSCRIPT_FOLDER + '\\knutsen2.bat'
DEFAULT_HOUDINI_BAT = HOUDINI_LAUNCHSCRIPT_FOLDER + '\\houdini_16.5.323_core.bat'
DEFAULT_HOUDINI_DEV_BAT = HOUDINI_LAUNCHSCRIPT_FOLDER + '\\houdini_16.5.323_core.bat'

def launch_qshot_debug():
	import subprocess
	subprocess.Popen(r'c:\python27\pythonw.exe "C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\MAIN.pyw"')
	bat = qshot.Path('').gettempdir() / 'qshot.bat'
	bat.write(r'c:\python27\python.exe "C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_debug.py"')
	bat.startfile()

QSTART = r'C:\python27\python.exe S:\pipeline\qscripts\studio\studio-alpha\studio\environment\environment.py'
PROGRAMS = {
<<<<<<< HEAD
    'nuke_versions': [
        'Nuke 11', 'NukeX 11', 'NukeX 11 Assist',
        'Nuke 11 (no scripts/plugins)',
        '-',
        'Nuke Studio',
        'HieroPlayer'],
    'nuke_default': 'Nuke 11',
    'nuke': {
        'Nuke 11':  {
            'icon': qicons.logos.nuke7,
            'execute': QSTART + ' nuke11 x'},

        'NukeX 11': {
            'icon': qicons.logos.nukeX7,
            'execute': QSTART + ' nuke11 x --nukex'},

        'NukeX 11 Assist': {
            'buttonLabel': 'Assist 11',
            'icon': qicons.logos.nuke7,
            'execute': QSTART + ' nuke11 x --nukeassist'},

        'Nuke 11 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_10_BAT + ' nuke11 x --safe -V'},
=======
    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist',
                      'Nuke 9 (no scripts/plugins)',
                      '-',
                      'Nuke 10', 'NukeX 10', 'NukeX 10 Assist',
                      'Nuke 10 (no scripts/plugins)',
                      '-',
                      'Nuke 10 Studio', 'Nuke 10 HieroPlayer',
                      '-',
                      'Nuke 11', 'NukeX 11', 'Nuke 11 Assist',
                      'Nuke 11 (no scripts/plugins)',
                      'Nuke dev',
                      '-',
                      'Nuke Studio',
                      'HieroPlayer'],
    'nuke_default': 'Nuke 11',
    'nuke': {
        'Nuke 9':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_10_BAT + ' nuke9'},

        'NukeX 9': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_10_BAT + ' nuke9 --nukex'},

        'NukeX 9 Assist': {
            'buttonLabel': 'Assist 9',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_10_BAT + ' nuke9 --nukeassist'},

        'Nuke 9 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_10_BAT + ' nuke9 --safe -V'},

        'Nuke 10':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_10_BAT + ' nuke10'},

        'NukeX 10': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_10_BAT + ' nuke10 --nukex'},

        'NukeX 10 Assist': {
            'buttonLabel': 'Assist 10',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_10_BAT + ' nuke10 --nukeassist'},

        'Nuke 10 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_10_BAT + ' nuke10 --safe -V'},

        # ---------------------------------------------------------------------
        # NEW VERSION - waiting for Henrik before we can switch to this...
        'Nuke 11': {
            'buttonLabel': 'Nuke 11',
            'icon': qicons.logos.nuke9,
            'execute': QSTART_NUKE + ' nuke projectname'},

        'NukeX 11': {
            'buttonLabel': 'NukeX 11',
            'icon': qicons.logos.nuke9,
            'execute': QSTART_NUKE + ' nukex projectname'},

        'Nuke 11 Assist': {
            'buttonLabel': 'Nk11 Ass',
            'icon': qicons.logos.nuke9,
            'execute': QSTART_NUKE + ' nukeassist projectname'},

##        'Nuke 11 (no scripts/plugins)': {
##            'buttonLabel': 'Nk Default',
##            'icon': qicons.logos.nuke9grey,
##            'execute': QSTART_NUKE + ' nuke projectname --safe -V'},

        'Nuke dev': {
            'buttonLabel': 'Nk Dev',
            'icon': qicons.logos.nuke_bomb,
            'execute': QSTART_NUKE + ' nuke projectname -qnuke dev'},
>>>>>>> fix/3.0-50

        'Nuke Studio': {
            'buttonLabel': 'Nk Studio',
            'icon': qicons.logos.nukeStudio,
<<<<<<< HEAD
            'execute': QSTART + ' nuke11 x --nukestudio'},
=======
            'execute': QSTART_NUKE + ' nukestudio projectname'},
>>>>>>> fix/3.0-50

        'HieroPlayer': {
            'buttonLabel': 'HieroPl',
            'icon': qicons.logos.hiero,
<<<<<<< HEAD
            'execute': QSTART + ' nuke11 x --player'},

        'Nuke 11 Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': QSTART + ' nuke11 x --nukestudio'},
        'Nuke 11 HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': QSTART + ' nuke11 x --player'},
=======
            'execute': QSTART_NUKE + ' hieroplayer projectname'}

        # ---------------------------------------------------------------------
        # UGLY OLD VERSION
##        'Nuke 11':  {
##                'icon': qicons.logos.nuke7,
##                'execute': NUKE_BAT + ' nuke11'},
##
##        'NukeX 11': {
##                'icon': qicons.logos.nukeX7,
##                'execute': NUKE_BAT + ' nuke11 --nukex'},
##
##        'NukeX 11 Assist': {
##                'buttonLabel': 'Assist 11',
##                'icon': qicons.logos.nuke7,
##                'execute': NUKE_BAT + ' nuke11 --nukeassist'},
##
##        'Nuke 11 (no scripts/plugins)': {
##                'buttonLabel': 'N Default',
##                'icon': qicons.logos.nuke9grey,
##                'execute': NUKE_10_BAT + ' nuke11 --safe -V'},
##
##        'Nuke Dev': { # THIS IS THE NEW SHIT ..................................
##            'buttonLabel': 'Nuke Dev',
##            'icon': qicons.logos.nuke_bomb,
##            'execute': QSTART_NUKE + ' nuke projectname -qnuke dev'},
##
##        'Nuke Studio': {
##                'buttonLabel': 'N Studio',
##                'icon': qicons.logos.nukeStudio,
##                'execute': NUKE_BAT + ' nuke11 --studio'},
##
##        'HieroPlayer': {
##                'buttonLabel': 'Hiero Pl',
##                'icon': qicons.logos.hiero,
##                'execute': NUKE_BAT + ' nuke11 --player'},
##
##        'Nuke 11 Studio': {
##                'buttonLabel': 'N Studio',
##                'icon': qicons.logos.nukeStudio,
##                'execute': NUKE_BAT + ' nuke11 --studio'},
##        'Nuke 11 HieroPlayer': {
##                'buttonLabel': 'Hiero Pl',
##                'icon': qicons.logos.hiero,
##                'execute': NUKE_BAT + ' nuke11 --player'},
        # ---------------------------------------------------------------------
>>>>>>> fix/3.0-50

        },

    'qshot2': {
        'Qshot':        [qicons.film.clapper_blue,
                        r'C:\qvisten_pipeline\qshot\qshot_main.pyw'],# % qshot.ROOT_PACKAGE],
        #'Qshot Debug':  [qicons.icons.command_prompt_16,
        #                 launch_qshot_debug],
        #'Qshot Dev':    [qicons.icons.firebug_16,
        #                 launch_qshot_debug],
        },


    'qshot3': {
        'Qshot':        [qicons.film.clapper_blue,
                           r"C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_main.pyw"],
##                        r'C:\qvisten_pipeline\qshot\qshot_main.pyw' % qshot.ROOT_PACKAGE],
        'Qshot Debug':  [qicons.icons.command_prompt_16,
                         launch_qshot_debug],
        'Qshot Dev':    [qicons.icons.firebug_16,
                         launch_qshot_debug],
        },

    'qshot_menuItems': ['Qshot', '-', 'Qshot Debug', '-', 'Qshot Previous Version'],

    'qube': {
        'WranglerView': {
            'buttonLabel': 'WranglerView',
            'icon': qicons.logos.qube,
            'write_bat': False,
            'execute': r'C:\Program Files (x86)\pfx\qube\bin\qube.exe'},

        'ArtistView': {
            'buttonLabel': 'ArtistView',
            'write_bat': False,
            'icon': qicons.logos.qube_artistview,
            'execute': r'C:\Program Files\pfx\qube\qubeArtistView\qubeArtistView.exe'},

        'QubeUi': {
            'buttonLabel': 'QubeUi beta',
            'write_bat': False,
            'icon': qicons.logos.qube_artistview,
            'execute': qshot.ROOT_PACKAGE + '/scripts/qubeui_beta.bat'}
    },

    'web': {
        'QWiki':          [qicons.logos.google_blue,
                           'https://sites.google.com/qvisten.no/qwiki/home'],
        'Install':        [qicons.actions.install,
                           'http://install.qvisten.no/'],
        'Licenses':       [qicons.icons.info_12,
                           'http://license_usage.qvisten.no/'],
        'Kutoppen Wiki':  [qicons.qvisten.kutoppen,
                           'https://sites.google.com/a/qvisten.no/kutoppen-wiki/home?pli=1'],
        'Elias Wiki':     [qicons.qvisten.elias,
                          'https://sites.google.com/a/qvisten.no/elias-wiki/'],
        'Sabeltann Wiki': [qicons.qvisten.sabeltann,
                           'https://sites.google.com/a/qvisten.no/sabeltann-wiki/'],
        'Rv Docs':        [qicons.apps.rv,
                           'http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html'],
        'Qube Docs':       [qicons.apps.qube,
                            'http://docs.pipelinefx.com/display/QUBE0610/Qube%21+Documentation'],
        'Tripletex':       [qicons.logos.tripletex,
                            'https://www.tripletex.no/'],
        'Google Chat':     [qicons.icons.very_happy,
                            'https://chat.google.com/'],
        'Diskover':        [qicons.apps.diskover,
                            'http://10.1.0.216/dashboard.php'],
        'SpiceWorks':     [qicons.icons.very_happy,
                           'http://spiceworks.qvisten.no/pro_users/login'],
        ##'Zabbix':     [qicons.icons.very_happy,
        ##                   'http://helpdesk:9675/dashboard']
    },
    'webpages': ['QWiki',
                 'Sabeltann Wiki',
                 'Kutoppen Wiki',
                 'Elias Wiki',
                 '-',
                 'Install',
                 'Licenses',
                 'Diskover',
                 #'Zabbix',
                 #'SpiceWorks',
                 '-',
                 'Tripletex',
                 'Google Chat',
                 '-',
                 'Rv Docs',
                 'Qube Docs',
                 ]
}

for name, entry in PROGRAMS['nuke'].items():
	entry['name'] = name