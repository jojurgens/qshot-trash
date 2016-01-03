import os, sys, time
import subprocess
import socket
def _start(x):
	os.startfile(x)

import qshot
from qshot import Path


# dont do this yet
# from qscripts_config import scriptdir, scriptdir_alpha
#import qshot
HERE = os.path.dirname(__file__).replace('\\', '/')
ICONS2 = HERE + '/icons/'

if 's:/' in HERE.lower():
	QSCRIPTS = HERE.split('/packages/')[0] + '/'
	PCKG     = QSCRIPTS + 'packages/'
	QSHOT    = PCKG + 'qshot/qshot_2_2/'
	ICONDIR  = PCKG + '/gui/resources/'
else:
	QSHOT = HERE.split('/apps/')[0] + '/'
	ICONDIR = os.path.dirname(QSHOT) + 'icons/'
	PCKG = 'S:/pipeline/qscripts/qscripts_current/qscripts/packages/'

QENV = os.path.dirname(os.path.dirname(QSHOT)) + '/qconfig/environment/environment_gui.pyw'

try:
	import qshot.icons2 as qicons
except:
	import _dependencies.icons as qicons

QTRAY_ICONS = HERE + '/icons/'
USERNAME = os.environ.get('USERNAME', os.environ.get('USER')).lower()
DEV_USERS = ('jo','steven','raymond','frode','alexander','carl')
_is_dev = 'jj' in __file__


def qSubmit(parent, *x):
	import qrender.gui.rendersubmit as rsub
	rsub.RenderSubmitGui()

def healthCheck(parent, *x):
	import qrender.gui.healthCheckGui as health
	health.HealthCheck(QtGui.QDialog(parent))

def qProject(parent, *x):
	import qproject.qproject_gui as qp
	import random
	qp.qProject_Gui.launch(parent,
	    child=True,
		PASS_WINDOW = False,
		project_name = 'test_project_%s' % random.randint(10000, 99999),
		product = 'create_project_tests'
	)


def launch_qshot(version, release=QSHOT, quiet=True):
	version = version.replace('.','_')
	scriptfile = (release + 'gui/MAIN.bat' % version,
                  release + 'MAIN.pyw' % version)[quiet]
	os.chdir(os.path.dirname(scriptfile))
	os.startfile(scriptfile)

##def launch_qshot_NEW(version, release=QSHOT, quiet=True):
##	##	version = version.replace('.','_')
##	##	if release=='current' or version=='2_1':
##	##		scriptfile = (release + 'qshot/qshot_%s/qshot/gui/MAIN.bat' % version,
##	##			          release + 'qshot/qshot_%s/qshot/MAIN.pyw' % version)[quiet]
##	##		os.chdir(os.path.dirname(scriptfile))
##	##		os.startfile(scriptfile)
##	##	else:
##	if quiet:
##		os.startfile(r'S:\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_2_2\launch.pyw')


def refresh_pth_file(version=''):
	if not version:
		if 'current' in __file__:
			version = 'current'
		else:
			version = 'beta'
	if version=='jj_local':
		os.system(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\install\set_paths.py")
		return

	script_root = 'S:/pipeline/qscripts/'
	#version = __file__.replace('\\','/').partition('qscripts')[2].split('_')[1].split('/')[0]
	set_paths_py = (script_root+'qscripts_%s/qscripts/install/set_paths.py' % version)
	print set_paths_py + '\n'
	import subprocess
	pr = subprocess.Popen('c:/python26/python.exe '+set_paths_py)#, creationflags=0x08000000)
	return pr
	#os.system(set_paths_py)

def kill_pythons():
	'''Kill all running instances of python.exe and pythonw.exe.'''
	#for i in range(10):
	os.system("taskkill /im python.exe /f")
	os.system("taskkill /im pythonw.exe /f")
	os.system("taskkill /im qshot.exe /f")
	os.system("taskkill /im qtray.exe /f")


def set_qscripts_version(qtray, what):
	qtray.setIcon(qtray.getIcon(die=True).getQIcon())
	from qshot.qt import QtGui
	QtGui.QApplication.processEvents()

	refresh_pth_file(what)
	if what=='jj_local':
		os.startfile('C:/Users/joju/OneDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qtools/systray.pyw')
	else:
		script_root = 'S:/pipeline/qscripts/'
		#os.system(script_root+'qscripts_%s/qscripts/install/set_paths.py' % what)
		os.startfile(script_root+'qscripts_%s/qscripts/packages/qtools/systray.pyw' % what)
		print (script_root+'qscripts_%s/qscripts/packages/qtools/systray.pyw' % what)
	qtray.hide()
	QtGui.QApplication.processEvents()
	time.sleep(3)
	sys.exit(0)
"""
def qube(debug=True):
	'''Start Qube. Todo: SysTray use thread rather than starting pyw.'''
	try:
##		exe = Path('c:/program files (x86)/pfx/qube/bin/qube.exe')
##		if not exe.exists():
##			exe = Path('c:/program files/pfx/qube/bin/qube.exe')
####		if not exe.exists():
####			import PyQt4.QtGui as QtGui
####			mess = QtGui.QMessageBox.critical(None, 'Fuck No',
####				                   'Could not find Qube',
####				                   QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)
####			return

		if debug:
			os.system(HERE+'/_start_qube.pyw debug')
		else:
			os.system(HERE+'/_start_qube.pyw')

	except:
		pass
"""

def rv(x32, revolver=False):
	import qconfig.environment as qenv
	if revolver:
		_start(qsconfig.revolver)
	elif x32:
		os.startfile(qenv.get_rv(version=32))
	else:
		os.startfile(qenv.get_rv())

def adobe_cc(parent):
	PASSWORD = 'kn4o9skn4o9s'
	from qshot.qt import QtGui
	dlg = QtGui.QDialog(parent)
	w = QtGui.QWidget()
	lb = QtGui.QLabel('Log in with it@qvisten.no\nPassword:')
	l = QtGui.QVBoxLayout(w)
	dlg.setLayout(l)
	t = QtGui.QLineEdit(PASSWORD)
	b = QtGui.QPushButton('Copy')
	def copyPassword(*x):
		clip = QtGui.QApplication.clipboard()
		clip.setText(PASSWORD)
		dlg.close()
	b.clicked.connect(copyPassword)
	l.addWidget(lb)
	l.addWidget(t)
	l.addWidget(b)
	dlg.show()
	return dlg


def kill_all_rvs(*x):
	'''Kill all running instances of RV Solo.'''
	os.system("taskkill /im rv.exe /f")

def qwiki(*x):
	import webbrowser
	webbrowser.open_new_tab('http://qwiki')


class __PATHS: # ide navigation hack
	pass

PROG = 'S:/pipeline/programfiles/'
_QUBE = r"C:\Program Files\pfx\qube\bin\qube.exe"
if not Path(_QUBE).exists():
	_QUBE = r"C:\Program Files (x86)\pfx\qube\bin\qube.exe"
PATHS = {
    'MovieDrop':          qshot.rootdir  + '/apps/export_movie/gui.pyw',
    'screenGrab':         qshot.rootdir + '/qt/tank/launch.pyw',
    'qRender':            PCKG  + 'qrender/qrender_2_1_1/qrender/gui/_launch_rendersubmit.pyw',
    'healthCheck':        PCKG  + 'qrender/qrender_2_1_1/qrender/gui/_launch_healthCheckGui.pyw',
    'qProject':           PCKG  + 'qproject/qproject_current/qproject/qproject_gui.pyw',

    'rv_license':         r'S:/pipeline/qscripts/qscripts_jj2/qscripts/apps/rv/license_watcher.py',
    'rv_retry':           r'S:\pipeline\qscripts\qscripts_jj2\qscripts\apps\qube\retry_jobs.py',

    'app_vlc':            PROG + 'video/VideoLAN/vlc.exe',
    'app_virtualdub':     PROG + 'video/VirtualDub-1.9.11-AMD64/Veedub64.exe',
    'app_djv':            PROG + 'video/djv-0.8.3-pre2_winxp-x86/bin/djv_view.exe',
    'app_faststone':      PROG + 'graphics/faststone_photo_resizer_3.1/FSResizer.exe',
    'app_context':        PROG + 'applications/Context/X-ConTEXT.exe',
    'app_notepad_pp':     PROG + 'applications/NotePad++/notepad++.exe',
    'app_beyond_compare': PROG + 'applications/Beyond Compare 3/BCompare.exe',
    'app_blender':        PROG + 'applications/Blender2.62/blender.exe',
    'app_wingIDE':        PROG + 'applications/Wing IDE 5.0/bin/wing.exe',
    'qube_artistview':    r"C:\Program Files\pfx\qube\bin\qubeArtistView.exe",
    'qubelocker':         r"C:\Program Files\pfx\qube\bin\qubeLocker.exe",
    'qube_wranglerview':  _QUBE,
    'app_lupas_rename':   PROG + 'util/rename/LupasRename/LupasRename.exe',
    'app_ReNamer':        PROG + 'util/rename/Renamer/ReNamer.exe',
    'maya2012':           HERE + '/maya2012_mtoa_0.22.0_2013_25_02.bat',
    'maya2014_current':   HERE + '/maya2014_current.bat',
    'maya2014_beta':      HERE + '/maya2014_beta.bat',
    'maya2014_jj':        HERE + '/maya2014_jj.bat',

    'dragonframe':        r"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe",
    'rv':                 r"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe",
    'qtake':              qshot.rootdir+'/programs/dragon/create_take_gui.pyw',
    'status':             qshot.rootdir+'/apps/task_status.pyw',
    'moviedrop':          qshot.rootdir+'/apps/export_movie/gui.pyw',
    'conform':            r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_window.pyw",
    'create_project':     'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw'
}
class __APP_ICONS: # ide navigation hack
	pass

APP_ICONS = {
    'app_blender':        Path(PATHS['app_blender']).parent / 'logo.png',
    'app_context':        Path(PATHS['app_context']).parent / 'logo.png',
    'app_notepad_pp':     Path(PATHS['app_notepad_pp']).parent / 'logo.png',
    'app_lupas_rename':   Path(PATHS['app_lupas_rename']).parent / 'logo.png',
    'app_ReNamer':        Path(PATHS['app_ReNamer']).parent / 'logo.png'
}

class __QVISTEN_TOOLS: # ide navigation hack
	pass


def show_qshot_dev():
	return 'qshot-dev' in __file__


QVISTEN_TOOLS =  {
        'group': 'Qvisten Pipeline',
        'children': [
                {'label': 'Qshot',
                 'icon': qicons.film.clapper_blue,
                 'start': r'C:\qvisten_pipeline\qshot\qshot\MAIN.pyw'
                },
                '-',
                {'label': 'QubeLocker',            'icon': ICONS2+'lock.png',     'start': PATHS['qubelocker']},
                {'label': 'Qube Artist View',      'icon': qicons.apps.qube_grey, 'start': PATHS['qube_artistview']},
                {'label': 'Qube WranglerView',     'icon': qicons.apps.qube,      'start': PATHS['qube_wranglerview']},

                '-',
                {'label': 'qWiki', 'icon': qicons.apps.wiki, 'func': qwiki},
                {
                    'label': 'Qvisten Tools',
                    'submenu': True,
                    'icon': qicons.qvisten.qvisten_black.str,
                    'children':[
                        {'label': 'MovieDrop',          'icon': qicons.launcher.QuickTime,'start': PATHS['MovieDrop']},
                        {'label': 'Submit Render',      'icon': qicons.qRender,           'start': PATHS['qRender']},
                        {'label': 'ScreenGrab',         'icon': qicons.film.camera,       'start': PATHS['screenGrab']},
                        {'label': 'Render HealthCheck', 'icon': qicons.healthCheck,       'start': PATHS['healthCheck']},
                        {'label': 'Create Project',     'icon': qicons.sg_project,        'start': PATHS['qProject'],    'visible': USERNAME in ('jo','jo')},
                        '-',
                        #{'label': 'Nuke Licenses',     'icon': qicons.apps.nuke, 'start': r"S:\pipeline\qscripts\qscripts_jj2\qscripts\apps\nuke\util\print_licenses.py"},
                        #'-',
                        {'label': 'Environment Setup',
                         'icon': qicons.icons.command_prompt_16,
                         'start': QENV},
##                        '-',
##                        {'label': 'qShot debug',
##                         'icon': qicons.film.clapper_blue,
##                         'start': r'C:\qvisten_pipeline\qshot\qshot\gui\main.bat'},
##
##                        {'label': 'qShot 1.6.5',
##                         'icon': qicons.Icon('S:/pipeline/qscripts/qscripts_current/qscripts/packages/gui/resources/icons/film/clapper.png'),
##                         'start': r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_1_6_5\qshot\main.pyw"}
                        ]
                    }
            ]
        }



class __RV: # ide navigation hack
	pass

RV = {
    'group': 'Rv',
    'children':[
            {
             'label': 'Rv',
             'icon': qicons.apps.rv,
             'submenu': True,
             'children': [
                 {
                     'label': 'Rv',
                     'icon': qicons.apps.rv,
                     'func': lambda x: rv(False),
                     'tooltip': ('Load Rv. If you have a local copy in c:/qvisten_pipeline, that one will be loaded. '
                                'Otherwise, the default version in S:/pipeline/programfiles/rv will be loaded')
                     #'start': HERE + '/rv.pyw'
                  },{
                     'label': 'Rv32 (.mov)',
                     'icon': qicons.apps.rv,
                     'func': lambda x: rv(True),
                     #'start': HERE + '/rv.pyw'
                  },
                '-',
                {'label': 'Kill All Rv\'s', 'icon': qicons.apps.rv_kill, 'func': kill_all_rvs, 'visible': _is_dev},
                #{'label': 'Retry Stuck Qube Rv Jobs', 'icon': qicons.apps.qube, 'start': PATHS['rv_retry']},
                #{'label': 'Show License Usage', 'icon': ICONDIR + 'logos/rv.png', 'start': PATHS['rv_license']},
                '-',{
                   'label': 'Open Rv Folder (server)',
                   'icon': qicons.folders.folder_open,
                   'start': r'S:\pipeline\programfiles\rv'
                },{
                   'label': 'Open Rv Folder (local)',
                   'icon':  qicons.folders.folder_open,
                   'start': r'C:\qvisten_pipeline\programfiles\rv\bin'
                },
            ]
         }
     ]
}

class __PYTHON: # ide navigation hack
	pass



local_icons = HERE + '/ui'
PYTHON = {
    'submenu': True,
    'label': 'Python',
    'icon': qicons.logos.python,
    'children':[
        {'label': 'Wing IDE',
         'icon': ICONS2 + 'wingIDE.png',
         'start': PATHS['app_wingIDE']},
        {
            'label': 'DreamPie',
            'icon': r"S:\pipeline\programfiles\python\DreamPie\dreampie.png",
            'start': r"S:\pipeline\programfiles\python\DreamPie\dreampie.bat"
        },
        '-',
##        {'label': 'IPython',
##         'icon': r"S:\pipeline\programfiles\python\python27_64_ipython\ipython.gif",
##         'start': r"S:\pipeline\programfiles\python\IPython.lnk"},
##
##        {'label': 'IPython Qt Console',
##         'icon': r"S:\pipeline\programfiles\python\python27_64_ipython\ipython.gif",
##         'start': r"S:\pipeline\programfiles\python\IPython QTConsole.lnk"},

        {'label': 'IPython Notebook',
         'icon': r"S:\pipeline\programfiles\python\python27_64_ipython\ipython.gif",
         'start': r"S:\pipeline\programfiles\python\IPython Notebook.lnk"},
        '-',
        {'label': 'MySQL Workbench',
         'icon': r"S:\pipeline\programfiles\python\MySQL Workbench 6.1 CE\mysql_icon.gif",
         'start': r"S:\pipeline\programfiles\python\MySQL Workbench 6.1 CE\MySQLWorkbench.exe"},

        {'label': 'SqlYog',
         'icon': r"S:\pipeline\programfiles\python\SQLyog Community\icon.png",
         'start': r"S:\pipeline\programfiles\python\SQLyog Community\SQLyogCommunity.exe"},
        '-',
        {'label': 'Logging',
         'icon': r"C:\qvisten_pipeline\qshot\external\logview\atagar.com__section_devLog.png",
         'start': r"C:\qvisten_pipeline\qshot_beta\external\logview\logview2.pyw"},
        '-',
        '-',
        {'label': 'qScripts_current',  'icon': qicons.folders.folder_open, 'start':  'S:/pipeline/qscripts/qscripts_current/qscripts'},
        {'label': 'qScripts_beta',     'icon': qicons.folders.folder_open, 'start':  'S:/pipeline/qscripts/qscripts_beta/qscripts'},
        {'label': 'Qshot All Versions','icon': qicons.folders.folder_open, 'start': r'S:\pipeline\qscripts\deploy'},
       '-',
        {'label': 'Open pth file',     'icon': qicons.logos.python,
        'func': lambda x: subprocess.Popen(('S:/pipeline/programfiles/applications/Context/X-ConTEXT.exe '
                                            'C:/Python26/python_script_paths.pth'))},
        '-',
        {'label': 'Kill all running Pythons',  'icon': qicons.logos.python,
         'func': lambda x: kill_pythons()},
    ]
}


class __PROGRAM_FILES: # ide navigation hack
	pass

PROGRAM_FILES = {
    'label': 'Programs',
    'submenu': True,
    'icon': qicons.executable,
    'children': [
        {'label': 'Adobe CC Login',          'icon': qicons.apps.adobe_cc,     'func': lambda x: adobe_cc(x),},
        #{'label': 'Qube',                   'icon': qicons.apps.qube,           'func': lambda *x: qube(debug=False)},
        #'start': HERE + '/rv.pyw'
        #{'label': 'Qube (debug mode)',      'icon': qicons.apps.qube,           'func': lambda *x: qube(debug=True)},
        '-',
        {'label': 'Context',                'icon': ICONS2+'context.png',        'start': PATHS['app_context']},
        {'label': 'NotePad++',              'icon': ICONS2+'notepadpp.png',      'start': PATHS['app_notepad_pp']},
        '-',
        {'label': 'Beyond Compare',          'icon': ICONS2+'beyond_compare.png', 'start': PATHS['app_beyond_compare']},
        {'label': 'SpaceSniffer',            'icon': ICONS2+'notepadpp.png',      'start': r"S:\pipeline\programfiles\util\SpaceSniffer.exe"},
       '-',
         {'label': 'Lupas Rename',           'icon': ICONS2+'lupas_rename.png',   'start': PATHS['app_lupas_rename']},
        {'label':  'ReNamer',                'icon': 'xxx',                       'start': PATHS['app_ReNamer']},
        '-',
        #{'label': 'VLC',                     'icon': qicons.apps.vlc,           'start': r"S:/pipeline/programfiles/video/VideoLAN/vlc.exe"},
        #{'label': 'DJV',                     'icon': qicons.apps.djv,           'start': PATHS['app_djv']},
        #{'label': 'VirtualDub',              'icon': qicons.apps.virtualdub,    'start': PATHS['app_virtualdub']},
        {'label': 'Faststone Photo Resizer', 'icon': ICONS2+'faststone_photo_resizer.png',  'start': PATHS['app_faststone']},
##        '-',
        #{'label': 'Blender',                 'icon': qicons.apps.blender,       'start': PATHS['app_blender']},
##        {'label': 'Maya 2012 - mtoa 0.22.0', 'icon': qicons.apps.maya,           'start': PATHS['maya2012']},
##        {'label': 'Maya - qScripts Release', 'icon': qicons.apps.maya,           'start': PATHS['maya2014_current'], 'visible': USERNAME in DEV_USERS},
##        {'label': 'Maya - qScripts Beta',    'icon': qicons.apps.maya,           'start': PATHS['maya2014_beta']},
##        {'label': 'Maya - qScripts Alpha',   'icon': qicons.apps.maya,           'start': PATHS['maya2014_jj'],      'visible': USERNAME in DEV_USERS},

    ]
}



##class __SWITCH_RESTART: # ide navigation hack
##	pass
##VERSION = {
##        'group': 'Programs',
##        'children':[{
##            'submenu': True,
##            'label': 'Restart/Switch',
##            'icon': qicons.actions.refresh,
##            'children':[
##
####                {'label': 'qScripts Release',  'icon': qicons.qvistenIcons.qvistenGreen,  'func': lambda x: set_qscripts_version(x, 'current')},
####                {'label': 'qScripts Beta',     'icon': qicons.qvistenIcons.qvistenYellow, 'func': lambda x: set_qscripts_version(x, 'beta')},
######                {'label': 'qScripts Alpha',    'icon': qicons.qvistenIcons.qvistenRed,    'func': lambda x: set_qscripts_version(x, 'jj2')},
####                {'label': 'qScripts Local',    'icon': qicons.qvistenIcons.qvistenBlue,   'func': lambda x: set_qscripts_version(x, 'jj_local'), 'visible': USERNAME=='jo'},
##                '-',
##                {'label': 'Restore qShot Defaults',
##                 'icon': qicons.film.clapper_red,
##                 'func': 'qshot_restore'},
##
####                {'label': 'qShot release',
####                 'icon': qicons.film.clapper_blue,
####                 'func': lambda x: launch_qshot('2.1', 'S:/pipeline/qscripts/qscripts_current/qscripts/packages/')
####                },
####                {'label': 'qShot beta',
####                 'icon': qicons.film.clapper_green,
####                 'func': lambda x: launch_qshot('2.1', 'S:/pipeline/qscripts/qscripts_beta/qscripts/packages/')
####                },
####                {'label': 'qShot alpha',
####                 'icon': qicons.film.clapper_red,
####                 'func': lambda x: launch_qshot('2.1', 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/')
####                },
##                '-',
##
##                {'label': 'Kill all running Pythons',  'icon': ICONDIR + 'logos/python-32.png',
##                 'func': lambda x: kill_pythons()},
##
##                {'label': 'Refresh Python Paths',  'icon': ICONDIR + 'logos/python-32.png',
##                 'func': lambda x: refresh_pth_file()}
##            ]}]}


class __CONTENTS: # ide navigation hack
	pass

CONTENTS = [
        QVISTEN_TOOLS,
        RV,
        {'group': 'Programs',
         'children':[PROGRAM_FILES]
        },{
        'group': 'Python',
        'children':[PYTHON]
        }
]


if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	w = adobe_cc()
	app.exec_()
	import qtools.systray
	qtools.systray.main()
