import os
import sys

_STUDIO = False
##try:
##	from studio.environment import Environment, Template
##	_STUDIO = True
##except:
STUDIO_SCRIPTDIR = ''
STUDIODEV_SCRIPTDIR = r'\\qfile02.qvisten.no\pipeline\pipeline\qscripts\studio\studio-dev'
for p in (r'\\qfile02.qvisten.no\pipeline\pipeline\qscripts\studio\studio-master',
          r'C:\Users\Jo\QVISTENSCRIPTS\studio\studio-master'):
	if os.path.exists(p):
		#sys.path.append(p)
		STUDIO_SCRIPTDIR = p
		break

##if _STUDIO:
##	#from studio.environment.environment import Environment, Template
##	#ENV = Environment('','')
##	#ENV.set_envs()
##	STUDIO_SCRIPTDIR = ENV.MAIN_SCRIPTDIR
##else:
##	MAIN_SCRIPTDIR = 'missing/'
##del ENV
try:
	import qshot
	import qshot.icons2 as qicons
except:
	# todo: get rid of silly Qshot dependency
	sys.path.append(Template.QSHOT)

QBOOT_PATH   = os.path.normpath(STUDIO_SCRIPTDIR + '/qboot.pyw')
NUKE_10_BAT  = r'\\qfile02.qvisten.no\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE_10.bat'
NUKE_BAT     = r'\\qfile02.qvisten.no\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'
NUKE_DEV_BAT     = r'\\qfile02.qvisten.no\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE-dev.bat'

MAYA_LAUNCHSCRIPT_FOLDER    = os.path.normpath(STUDIO_SCRIPTDIR + '/launchers')
MAYABETA_LAUNCHSCRIPT_FOLDER = os.path.normpath(STUDIODEV_SCRIPTDIR + '/launchers')
HOUDINI_LAUNCHSCRIPT_FOLDER = os.path.normpath(STUDIO_SCRIPTDIR + '/launchers/houdini')

DEFAULT_MAYA_BAT    = MAYA_LAUNCHSCRIPT_FOLDER + '\\sabeltann.bat'
DEFAULT_MAYABETA_BAT= MAYABETA_LAUNCHSCRIPT_FOLDER + '\\sabeltann.bat'
DEFAULT_HOUDINI_BAT = HOUDINI_LAUNCHSCRIPT_FOLDER + '\\houdini_16.5.323_core.bat'

def launch_qshot_debug():
	import subprocess
	subprocess.Popen(r'c:\python27\pythonw.exe "C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\MAIN.pyw"')
	bat = qshot.Path('').gettempdir() / 'qshot.bat'
	bat.write(r'c:\python27\python.exe "C:\qvisten_pipeline\qshot-dev\qshot\gui\main.py" logging')
	bat.startfile()


PROGRAMS = {
    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist',
                      'Nuke 9 (no scripts/plugins)',
                      '-',
                      'Nuke 10', 'NukeX 10', 'NukeX 10 Assist',
                      'Nuke 10 (no scripts/plugins)',
                      '-',
                      'Nuke 10 Studio', 'Nuke 10 HieroPlayer',
                      '-',
                      'Nuke 11', 'NukeX 11', 'NukeX 11 Assist',
                      'Nuke 11 (no scripts/plugins)',
                      'Nuke 11 dev',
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

        'Nuke 11':  {
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT + ' nuke11'},

        'NukeX 11': {
            'icon': qicons.logos.nukeX7,
            'execute': NUKE_BAT + ' nuke11 --nukex'},

        'NukeX 11 Assist': {
            'buttonLabel': 'Assist 11',
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT + ' nuke11 --nukeassist'},

##        'Nuke 11-beta':  {
##            'icon': qicons.logos.nuke7,
##            'execute': NUKE_BAT + ' nuke11'},
##
##        'NukeX 11-beta': {
##            'icon': qicons.logos.nukeX7,
##            'execute': NUKE_BAT + ' nuke11 --nukex'},
##
##        'NukeX 11 Assist-beta': {
##            'buttonLabel': 'Assist 11',
##            'icon': qicons.logos.nuke7,
##            'execute': NUKE_BAT + ' nuke11 --nukeassist'},

        'Nuke 11 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_10_BAT + ' nuke11 --safe -V'},

        'Nuke 11 dev': {
            'buttonLabel': 'N Dev',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_DEV_BAT + ' nuke11'},

        'Nuke Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': NUKE_BAT + ' nuke11 --studio'},
        'HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': NUKE_BAT + ' nuke11 --player'},

        'Nuke 11 Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': NUKE_BAT + ' nuke11 --studio'},
        'Nuke 11 HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': NUKE_BAT + ' nuke11 --player'},

      },

    'qshot': {
        'Qshot':        [qicons.film.clapper_blue,
                        r'%s\qshot_main.pyw' % qshot.ROOT_PACKAGE],
        'Qshot 2.7.7':   [qicons.film.clapper_red,
                         r'S:\pipeline\qscripts\deploy\qshot_2.7.7\qshot_main.pyw'],
        'Qshot 3.0 Debug':   [qicons.film.clapper_red,
                              r"C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_debug.py"],
        },

    'qshot_menuItems': ['Qshot', '-', 'Qshot 2.7.7', 'Qshot 3.0 Debug'],


    'qube': {
        'WranglerView': [qicons.logos.qube, 'sldslklskd'],
        'ArtistView': [qicons.logos.qube_artistview, 'sldslklskd'],
        },

    'web': {
        'QWiki':          [qicons.logos.google_sites_16,
                           'https://sites.google.com/qvisten.no/qwiki/home'],
        'Install':        [qicons.actions.install,
                           'http://install.qvisten.no/'],
        'Licenses':       [qicons.icons.info_12,
                           'http://license_usage.qvisten.no/'],
        #'Kutoppen Wiki':  [qicons.qvisten.kutoppen,
        #                   'https://sites.google.com/a/qvisten.no/kutoppen-wiki/home?pli=1'],
        #'Elias Wiki':     [qicons.qvisten.elias,
        #                  'https://sites.google.com/a/qvisten.no/elias-wiki/'],
        #'Sabeltann Wiki': [qicons.qvisten.sabeltann,
        #                   'https://sites.google.com/a/qvisten.no/sabeltann-wiki/'],
        'Rv Docs':        [qicons.apps.rv,
                           'http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html'],
        'Qube Docs':       [qicons.apps.qube,
                            'http://docs.pipelinefx.com/display/QUBE0610/Qube%21+Documentation'],
        'Tripletex':       [qicons.logos.tripletex,
                            'https://www.tripletex.no/'],
        'Google Chat':     [qicons.icons.very_happy,
                            'https://chat.google.com/'],
        'SpiceWorks':      [qicons.icons.very_happy,
                           'http://helpdesk:9675/dashboard'],
        'QFile02':         [qicons.actions.render,
                           'http://qfile02.qvisten.no/netdata/#;theme=white;help=true'],
        'Storage01':       [qicons.actions.render,
                           'http://storage01.qvisten.no/netdata/#;theme=white;help=true']
    },
    'webpages': ['QWiki',
                 #'Sabeltann Wiki',
                 #'Kutoppen Wiki',
                 #'Elias Wiki',
                 '-',
                 'Install',
                 'Licenses',
                 #'Zabbix',
                 #'SpiceWorks',
                 '-',
                 'Tripletex',
                 'Google Chat',
                 '-',
                 'Rv Docs',
                 'Qube Docs',
                 '-',
                 'SpiceWorks',
                 'QFile02',
                 'Storage01',
                 ]
}