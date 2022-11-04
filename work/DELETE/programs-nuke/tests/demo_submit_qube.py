import sys
import os

def launchgui(qubeguiPath='', submitDict=None, movieDict=None, guiargs=''):
	'''launch the QubeGUI with the specified parameters'''

	# Construct command for the specific platforms
	def build_command(qubeguiPath, cmdDict):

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
		return cmd


	cmdDict = {
		'qubeguiPath': qubeguiPath,
		'qubeguiArgString': '',
	}
	if submitDict:
		cmdDict['qubeguiArgString'] += ' --submitDict "%s"'%submitDict
	if guiargs:
		cmdDict['qubeguiArgString'] += ' '+guiargs

	cmd = build_command(qubeguiPath, cmdDict)

##	print '-'*80
##	print cmd
##	print '-'*80


	result = os.system(cmd)
	if result:
		raise Exception('Submit failed')


ARGS = {'agenda_timeout': 604800,
        'cpus': 5,
        'groups': 'nuke',
        'max_cpus': -1,
        'name': 'hakke: q001.0_s003.0_comp_v003_torbjorn (nuke, jo)',
        'omitgroups': 'hq',
        'omithosts': 'sm01,sm05,sm06',
        'package': {'cmdline': '"S:/pipeline/programfiles/applications/Nuke10Current/Nuke10.0.exe" -t -ix "G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/comp/q001.0_s003.0_comp_v003_torbjorn.nk"  --X "G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/comp/q001.0_s003.0_comp_v003_torbjorn.nk"  --Pf "G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/comp/q001.0_s003.0_comp_v003_torbjorn.log"  QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP',
                    'executable': 'S:/pipeline/programfiles/applications/Nuke10Current/Nuke10.0.exe',
                    'executeNodes': '',
                    'range': '1-60',
                    'rangeChunkSize': 10,
                    'rangeExecution': 'chunks:10',
                    'script': 'G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/comp/q001.0_s003.0_comp_v003_torbjorn.nk'},
        'priority': 40,
        'prototype': 'pyCmdrange',
        'reservations': 'host.processors=1+,license.nuke_i=1,global.xxx=6',
        'retrysubjob': 3,
        'retrywork': 3,
        'retrywork_delay': 30,
        'timeout': 604800}

launchgui(submitDict=ARGS)