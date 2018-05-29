import qshot
import qshot.icons2 as qicons
QBOOT_PATH = r"S:\pipeline\qscripts\studio\studio-dev\qboot.pyw"
NUKE_BAT = r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'
NUKE_BAT_BETA = r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE-qnuke_beta.bat'
MAYA_LAUNCHSCRIPT_FOLDER = r"S:\pipeline\qscripts\studio\studio-dev\launchers"


STUDIO_DIR = r'S:\pipeline\qscripts\studio\studio_1.0\studio'
if 'qshot-dev' in __file__:
	STUDIO_DIR = r'S:\pipeline\qscripts\studio\studio-dev\studio'


def launch_qshot_debug():
	import subprocess
	subprocess.Popen(r'c:\python27\pythonw.exe "C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\MAIN.pyw"')
	bat = qshot.Path('').gettempdir() / 'qshot.bat'
	bat.write(r'c:\python27\python.exe "C:\qvisten_pipeline\qshot-dev\qshot\gui\main.py" logging')
	bat.startfile()

PROGRAMS  = {
    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist',
                      'Nuke 9 (no scripts/plugins)',
                      '-',
                      'Nuke 10', 'NukeX 10', 'NukeX 10 Assist',
                      'Nuke 10 (no scripts/plugins)',
                      '-',
                      'Nuke 10 Studio', 'Nuke 10 HieroPlayer',
                      '-',
                      'Nuke 11 (Old qscripts)', 'NukeX 11 (Old qscripts)',
                      '-',
                      'Nuke 11', 'NukeX 11', 'NukeX 11 Assist',
                      'Nuke 11 (no scripts/plugins)',
                      '-',
                      'Nuke Studio',
                      'HieroPlayer'],
    'nuke_default': 'Nuke 10',
    'nuke': {
        'Nuke 9':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke9'},

        'NukeX 9': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_BAT + ' nuke9 --nukex'},

        'NukeX 9 Assist': {
            'buttonLabel': 'Assist 9',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke9 --nukeassist'},

        'Nuke 9 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke9 --safe -V'},

        'Nuke 10':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke10'},

        'NukeX 10': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_BAT + ' nuke10 --nukex'},

        'NukeX 10 Assist': {
            'buttonLabel': 'Assist 10',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke10 --nukeassist'},

        'Nuke 10 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke10 --safe -V'},


        'Nuke 11 (Old qscripts)':  {
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT + ' nuke11'},

        'NukeX 11 (Old qscripts)': {
            'icon': qicons.logos.nukeX7,
            'execute': NUKE_BAT + ' nuke11 --nukex'},

        'Nuke 11':  {
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT_BETA + ' nuke11'},

        'NukeX 11': {
            'icon': qicons.logos.nukeX7,
            'execute': NUKE_BAT_BETA + ' nuke11 --nukex'},

        'NukeX 11 Assist': {
            'buttonLabel': 'Assist 11',
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT_BETA + ' nuke11 --nukeassist'},

        'Nuke 11-beta':  {
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT_BETA + ' nuke11'},

        'NukeX 11-beta': {
            'icon': qicons.logos.nukeX7,
            'execute': NUKE_BAT_BETA + ' nuke11 --nukex'},

        'NukeX 11 Assist-beta': {
            'buttonLabel': 'Assist 11',
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT_BETA + ' nuke11 --nukeassist'},

        'Nuke 11 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke11 --safe -V'},

        'Nuke Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': NUKE_BAT_BETA + ' nuke11 --studio'},
        'HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': NUKE_BAT_BETA + ' nuke11 --player'},

        'Nuke 10 Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': NUKE_BAT_BETA + ' nuke10 --studio'},
        'Nuke 10 HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': NUKE_BAT_BETA + ' nuke10 --player'},

      },
    'houdini': {
        'Houdini 15.0 Elias': {
            'buttonLabel': 'Hou 15.0',
            'icon': qicons.logos.houdini,
            'execute': r"N:\elias\houdini_15.0_elias.bat"},
        'Houdini 15.5 Elias': {
            'buttonLabel': 'Hou 15.5',
            'icon': qicons.logos.houdini,
            'execute': r"N:\elias\houdini_15.0_elias.bat"}},
    'houdini_versions': ['Houdini 15.0 Elias', 'Houdini 15.5 Elias'],


    'qshot': {
        'Qshot':        [qicons.film.clapper_blue,
                        r'%s\qshot_main.pyw' % qshot.ROOT_PACKAGE],
        'Qshot Debug':  [qicons.icons.command_prompt_16, launch_qshot_debug],
        'Qshot 2.7':   [qicons.film.clapper_red,
                         r'C:\qvisten_pipeline\qshot_testing\qshot-2.7\qshot_main.pyw'],
        'Qshot Previous Version':  [qicons.film.clapper_green,
                                    r"S:\pipeline\qscripts\deploy\qshot_2_6_10\qshot_main.pyw"],
        'Qshot Dev':    [qicons.icons.firebug_16,
                         launch_qshot_debug],
        },

    'qshot_menuItems': ['Qshot', '-', 'Qshot Debug', '-', 'Qshot 2.7', 'Qshot Previous Version'],

    #'maya': dict((name, [qicons.logos.maya, path]) for name,path in MAYA_VERSIONS),

    'qube': {
        'WranglerView': [qicons.logos.qube,
                         'sldslklskd'],
        'ArtistView': [qicons.logos.qube_artistview,
                       'sldslklskd'],
        },

    'web': {
        'qWiki':      [qicons.logos.google_sites_16,
                       'https://sites.google.com/a/qvisten.no/qwiki/'],
        'Install':    [qicons.actions.install,
                       'http://install.qvisten.no/'],
        'Licenses':   [qicons.icons.info_12,
                       'http://license_usage.qvisten.no/'],
        'Kutoppen Wiki': [qicons.qvisten.kutoppen,
                          'https://sites.google.com/a/qvisten.no/kutoppen-wiki/home?pli=1'],
        'Elias Wiki': [qicons.qvisten.elias,
                       'https://sites.google.com/a/qvisten.no/elias-wiki/'],
        'Sabeltann Wiki': [qicons.qvisten.kutoppen,
                  'https://sites.google.com/a/qvisten.no/sabeltann-wiki/'],
        'Rv Docs': [qicons.apps.rv,
                    'http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html'],
        'Qube Docs': [qicons.apps.qube,
                    'http://docs.pipelinefx.com/display/QUBE/Qube%21+Documentation'],
        'Tripletex': [qicons.logos.tripletex,
                    'https://www.tripletex.no/']
    },
    'webpages': ['qWiki','Install','Licenses','Kutoppen Wiki','Elias Wiki','-','Tripletex']
}