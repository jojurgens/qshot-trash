import os
import os.path
import sys
import pprint
import nuke
import qshot.programs.nuke as qnuke
reload(qnuke)
import qscripts_config as qsconfig
reload(qsconfig)

import qshot.loggers as loggers
debug = loggers.register_logger('apps.nuke.menus.qube_menu').debug


NUKE_PATH = os.path.dirname(os.path.dirname(__file__))
RVIO = False

def addMenuItems():
    _iconpath = "S:/pipeline/qscripts/qscripts_current/qscripts/packages/gui/resources/applications/qube.png"

    menubar = nuke.menu('Nuke')
    renderMenu = menubar.findItem('Render')
    if renderMenu == False:
        renderMenu = menubar.addMenu('&Render')
    renderMenu.addSeparator()

    renderMenu.addCommand("Qube: Render All...",
                          ("import qshot.programs.nuke.submit_qube as sub;"
                           "reload(sub);"
                           "sub.submit_from_nuke(gui=True, submitted_from='nuke_gui')"),
                          icon = r"C:/qvisten_pipeline/qshot/icons/logos/nuke8.png")

    renderMenu.addCommand("Qube: Render Selected (beta)...",
                          ("import qshot.programs.nuke.submit_qube as sub;"
                           "reload(sub);"
                           "sub.submit_from_nuke(gui=True, submitted_from='nuke_gui', selected_only=True)"),
                          icon = r"C:/qvisten_pipeline/qshot/icons/logos/nuke8.png")

# Construct command for the specific platforms
def build_command(qubeguiPath, cmdDict):
    print 'build_command',locals()
    debug('build_command: '+str(locals()))

    if sys.platform[:3] == 'win':
        if cmdDict.get('qubeguiPath', '') == '':
            cmdDict['qubeguiPath'] = 'C:/Program Files/pfx/qube/bin/qube.exe'
        if not os.path.exists(cmdDict['qubeguiPath']):
            cmdDict['qubeguiPath'] = 'C:/Program Files (x86)/pfx/qube/bin/qube.exe'
        cmd = r'start "QubeGUI Console" /B "%(qubeguiPath)s" %(qubeguiArgString)s'% cmdDict
    elif sys.platform == 'darwin':
        if cmdDict['qubeguiPath'] == '': cmdDict['qubeguiPath'] = '/Applications/pfx/qube/qube.app'
        cmd = r'%(qubeguiPath)s/Contents/MacOS/qube %(qubeguiArgString)s >/dev/null 2>&1  &'% cmdDict
    elif sys.platform[:5] == 'linux':
        if cmdDict['qubeguiPath'] == '': cmdDict['qubeguiPath'] = '/usr/local/pfx/qube/bin/qube'
        cmd = r'%(qubeguiPath)s %(qubeguiArgString)s >/dev/null 2>&1  &'% cmdDict
    else:
        raise "Unknown platform"

    debug(cmd); print cmd
    return cmd


def launchgui(qubeguiPath='', submitDict=None, movieDict=None, guiargs=''):
    '''launch the QubeGUI with the specified parameters'''
    debug('')
    # Construct parameter list
    cmdDict = {
                'qubeguiPath': qubeguiPath,
                'qubeguiArgString': '',
              }
    if submitDict:
        cmdDict['qubeguiArgString'] += ' --submitDict "%s"'%submitDict
    if guiargs:
        cmdDict['qubeguiArgString'] += ' '+guiargs

    cmd = build_command(qubeguiPath, cmdDict)


    print 'Nuke submit:'
    print cmd
    pprint.pprint(submitDict)
    print '-'*80


    # Run command
    print("\n NUKE COMMAND:\n%s"%cmd)
    #nuke.tprint("COMMAND: %s"%cmd)
    os.system(cmd)

    if movieDict:
        movieDict.update({
                'qubeguiPath': qubeguiPath,
                'qubeguiArgString': ' --submitDict "%s"' % movieDict,
              })
        cmd = build_command(qubeguiPath, movieDict)
        print("\n RVIO COMMAND:\n%s"%cmd)
        #nuke.tprint("COMMAND: %s"%cmd)
        os.system(cmd)



def submitNuke_render(executeNodes='', sapphire=False):
    '''launch the qubegui submit dialog for nuke'''
    debug('submitNuke_render (%s)'+__file__)

    allNodes = nuke.allNodes()
    allNodes_Write  = [str(i.name()) for i in allNodes if i.Class() == 'Write']
    allNodes_Viewer = [str(i.name()) for i in allNodes if i.Class() == 'Viewer']
    nuke.tprint(allNodes_Write)
    nuke.tprint(allNodes_Viewer)

    range = '%s-%s' % (int(nuke.animationStart()), int(nuke.animationEnd()))
    rangeInc = int(nuke.animationIncrement())
    if rangeInc > 1:
        range += 'x%s' % rangeInc

    user = os.environ.get('USER', os.environ.get('USERNAME', 'unknown'))
    name = os.path.basename(str(nuke.root().name()))
    name = os.path.basename(str(nuke.root().name())) + ' (nuke, %s)' % user

    reservations = 'host.processors=1+,global.nuke=1'
    errors_regex = ''

    if sapphire:
        reservations = 'host.processors=1+,global.nuke=1,global.sapphire=1'
        errors_regex = '^.*\b(Sapphire License Error)'
        name = name.replace('(nuke', '(nuke sapphire')

    nuke_exe = r"S:/pipeline/programfiles/applications/Nuke7.0v8/Nuke7.0.exe"

    submitDict = {
        'cpus': 5, # todo: config license count
        'name'      : name, # jj
        'prototype' : 'cmdrange',
        'priority': 40, #jj todo: dbconfig priority
        'groups': ['nuke', 'nuke_sapphire'][sapphire],
        'reservations': reservations,#jj
        'env': {'NUKE_PATH': NUKE_PATH,
                'FOUNDRY_LICENSE': qenv.getenv('FOUNDRY_LICENSE_FILE'),
                'SUBMITTED_FROM': __file__,
                },
        'package' : {
            # path to Nuke server install - automatically set to Nuke 6 or 7,
            # depending on which version of Nuke this is called from
            'executable': nuke_exe,
            'simpleCmdType': 'Nuke (cmdline)',
            'script': str(nuke.root().name()),
            'rangeChunkSize': 50,
			'rangeExecution': 'chunks:50',
            'range' : range,
            'executeNodes' : executeNodes,
            'allNodes_Write' : ','.join(allNodes_Write),
            }
        }

    launchgui(submitDict=submitDict)


def submitNuke_renderAll(sapphire=False):
    return submitNuke_render(executeNodes='', sapphire=sapphire)


def submitNuke_renderSelected(sapphire=False):
    executeNodes = ','.join([i.name() for i in nuke.selectedNodes()])
    return submitNuke_render(executeNodes=executeNodes, sapphire=sapphire)
