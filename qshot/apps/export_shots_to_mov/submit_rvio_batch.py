import datetime as dt
import sys
import pprint

sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_3')
import qshot.programs.qube._qb as qb
#sys.path.pop(0) # maybe it's pyd path
import qshot
from qrender import config as rconfig
from qshot import Path

DELETE_EXISTING = """

def delete_existing_files(entry):
    files = Path(entry['parent_dir']).files(entry['match'])
    for f in files:
        try:
            f.remove()
            print 'Delete', f
        except Exception as err:
            print 'ERROR deleting', f
"""

BATCH_TEMPLATE_QUBE = """# -*- coding: utf-8-*-

import sys, subprocess, pprint, datetime, time, os
sys.path.append(r'C:\qvisten_pipeline\qshot')
from qshot import Path

BATCH_COMMANDS = {0}
DELETE_EXISTING

if __name__=='__main__':
    print '-' * 100
    print 'SYS.ARGV:', sys.argv
    if len(sys.argv)==1:
        raise RuntimeError('Command arguments error')

    if sys.argv[1] == 'QB_FRAME_NUMBER':
        print 'Use environment variable QB_FRAME_NUMBER: %s' % os.getenv('QB_FRAME_NUMBER')
        index = int(os.getenv('QB_FRAME_NUMBER'))
    else:
        index = int(sys.argv[1])
    action = sys.argv[2]

    print '\\nCOMMAND: "%s %s %s %s\\n"' % (sys.executable, sys.argv[0], index, action)

    entry = BATCH_COMMANDS[index]

    if action == 'rvio':
        print 'Run Rvio job %i of %i' % (index+1, len(BATCH_COMMANDS))

        if entry.get('delete_existing'):
            delete_existing_files(entry['delete_existing'])

        #pprint.pprint(entry)
        print 'Writing '+entry['output']

        parentdir = os.path.dirname(entry['output'])
        if not os.path.exists(parentdir):
            print "Create output folder '%s'" % parentdir
            os.mkdir(parentdir)

        print 'Execute Rvio command'
        process = subprocess.Popen(entry['command'])
        print 'RESULT:', process.communicate()

        print '-'*80
        print 'Finished %i of %i' % (index+1, len(BATCH_COMMANDS))
        print 'COMMAND:', entry['command']
        print entry['output']

    elif action=='qshot':
        cmd = ('"C:/python27/python.exe"'
               ' "C:/qvisten_pipeline/qshot/qshot2/qshot/entities/version/scan_folders_command_4.py"'
               ' {{projectname}} {{step}} {{shotname}}').format(**entry)

        process = subprocess.Popen(cmd)
        process.communicate()
    print 'Done'""".replace('DELETE_EXISTING',DELETE_EXISTING)

BATCH_TEMPLATE_STANDALONE = """# -*- coding: utf-8-*-

import sys, subprocess, pprint, datetime, time, os
sys.path.append(r'C:\qvisten_pipeline\qshot')
from qshot import Path

BATCH_COMMANDS = {0}
DELETE_EXISTING

if __name__=='__main__':
    tm = time.time()
    for i, entry in enumerate(BATCH_COMMANDS):
        output = Path(entry['output'])
        if not entry.get('overwrite') and output.exists(): # this gonna fail on imseq %04d etc
            print 'Skip job %i of %i - %s' % (i+1, len(BATCH_COMMANDS), output)
        else:
            if entry['delete_existing']:
                delete_existing_files(entry['delete_existing'])
            output.parent.mkdir()
            #output.parent.startfile()
            print '-'*80
            pprint.pprint(entry)
            print '-'*80
            print 'Writing '+entry['output']
            process = subprocess.Popen(entry['command'])
            print 'RESULT:', process.communicate()
            print '-'*80
            print 'Finished %i of %i' % (i+1, len(BATCH_COMMANDS))
            print entry['command']
            print entry['output']
    print 'Finished all in %s seconds/%s minutes' % (round(time.time()-tm, 1),
                                                     round((time.time()-tm)/60, 1))
""".replace('DELETE_EXISTING',DELETE_EXISTING)

def add_timeout(args):
	args.update({
		'callbacks': [{'language': 'qube',
		               'triggers': 'timeout-work-self-*',
		               'code': 'fail-work-self'}],
		'agendatimeout': 1
	})

def submit_batch_command(what='create', projectname='', qube=True, entries=None):
	"""Write a batch file for rendering multiple movies with just one Qube job.

	[{'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2017-03-22\\22\\caff8770-0f4a-11e7-ae77-180373326c4f.rv  -outfps 25  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfile02\\knerten4\\editorial\\sequences\\q001.0\\shots\\shoot\\q001.0_s001.0_shoot.mov"',
	  'movie': 'N:/knerten4/editorial/sequences/q001.0/shots/shoot/q001.0_s001.0_shoot.mov',
	  'movie_date': datetime.datetime(2017, 3, 22, 22, 57, 46, 2),
	  'shot_code': u'q001.0_s001.0',
	  'shot_id': 30446L,
	  'version_code': u'q001.0_s001.0_shoot_SC1A_2S001',
	  'version_id': 67498L},
	"""
	if not entries:
		print 'WARNING: No jobs defined. Aborting.'
		return None, None, None
	# backw compatibility fix
	for entry in entries:
		if 'movie' in entry:
			entry['output'] = entry.pop('movie')

	batchfile = Path(r'S:\pipeline\qube\qube_batch\quicktime_export.py').append_date(now=True)
	if qube:
		batchfile.write(BATCH_TEMPLATE_QUBE.format(pprint.pformat(entries)))
	else:
		batchfile.write(BATCH_TEMPLATE_STANDALONE.format(pprint.pformat(entries)))

	if len(entries)==1:
		range_str = '0'
	else:
		range_str = '%i-%i' % (0, len(entries)-1)
	instances = [len(entries), 5][len(entries)>5]

	if projectname:
		projectname += ': '

	if qube:
		ARGS = {
			'name': ('%sqshot_batch_rvio (%s - %s %i versions)'\
				     % (projectname, qshot.LoggedInUser.name, what, len(entries))),
			'agenda':    qb.genchunks(1, range_str),
			'agenda_timeout': 60,
			#'retrysubjob':    5,
			#'retrywork':      5,
			#'prod_shot':     entry['shot_code'],
			#'prod_dept':     'comp',
			#'prod_shot':     entry['shot_code'],
			#'label':         UUID,
			#'label':         UUID,
			#'hosts': 'rb25,Stasjon78',
			'cpus':           instances,
			'prototype':     'pyCmdrange',
			'priority':      20,
			'prod_show':     projectname,
			'groups':        'rvio',
			'omitgroups':    'sm',#['sm','hq'][projectname=='solan2'],# yeah yeah watev
			'kind':          'rvio',
		    'notes':         '\n'.join([x['output'] for x in entries]),
			'reservations':  'host.processors=1+,global.rvio=1',
		    'agenda_postflights': str(('%s %s QB_FRAME_NUMBER qshot'
		                               % (qshot.PYTHON, batchfile))),
			'package' : {
				'cmdline':          str(('%s %s QB_FRAME_NUMBER rvio'
				                         % (qshot.PYTHON, batchfile))),
				'prototype':       'cmdrange',
				'priority':         30,
				'padding':          0,
				'range':            range_str,
				'regex_errors':     rconfig.get_regex_errors('rvio'),
				'regex_highlights': rconfig.regex_highlights['rvio'],
				'regex_outputPaths': '^Writing (.*%s)$' % entries[0]['output'].split('.')[-1],
		        #'postflight':
				'_SUBMITTED_FROM': str(__file__),
				'_QSHOT_VERSION': str(qshot.__detailed_version__)
			}
		}
		job = qb.submit(ARGS)[0]
		print 'Batchfile:', batchfile
		print 'Qube job: ', job['id']
		return batchfile, job
	else:
		return batchfile, None


def submit_rvio_to_qube(projectname, cmd):
	"""Submit individual Rvio jobs to Qube:"""
	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()

	command = str(cmd)
##    if '.dpx' in cmd:
##        # solan dpx hack
##        command = command.replace('\\','/')
##        command = command.replace('.mov', '-dpx.mov')
##        #command = command.replace('/sequences/','/dpx/')

	ARGS = {
		'name': '%s-%s-(rvio)' % (projectname, name),
		'cpus':         1, # ?
		'groups':       'rvio',
		'omitgroups':   'sm',#['sm','hq'][projectname=='solan2'],# yeah yeah watev
		'prototype':    'cmdline',
		'priority':     20,
		'reservations': 'host.processors=1+,global.rvio=1',
		'callbacks':    [{'language': 'qube',
		                  'triggers': 'timeout-work-self-*',
		                  'code': 'fail-work-self'}],
		'agendatimeout': 1,
		'prod_show': projectname,
		#'agenda':   None, # qb.genchunks(1, '1'), # don't split job
		'package': {'-o':         cmd.split('"')[-2],
		            '-codec':     cmd.codec,
		            '-quality':   cmd.quality,
		            '-outfps':    cmd.outfps,
		            #'-overlay':   self._get_overlay(frameburn),# temp hack
		            '-rthreads':  cmd.rthreads,
		            '-outgamma':  cmd.outgamma,
		            #'-outres':    cmd.outres,
		            '-v': 1,  # verbose
		            'cmdline': command,
		            'executable':        cmd.executable,
		            #'input':             '[%s]' % cmd.split('[ ')[1].split(' ]')[0],
		            'rangeExecution':    'individual',
		            'simpleCmdType':     'RV (rvio)',
		            'regex_errors':      rconfig.get_regex_errors('rvio'),
		            'regex_highlights':  rconfig.regex_highlights['rvio'],
		            'regex_outputPaths': rconfig.regex_outputPaths['rvio'],
		            #'agendatimeout': 44,
		            }}
	# retrysubjob retrywork retrywork_delay
	try:
		# eventually we'll make it possible to resubmit these jobs in qube, but it
		# doesnt work yet
		ARGS['resize'] = cmd.outres.strip()[8:]
	except:
		pass
	for k, v in ARGS.items():
		if isinstance(v, unicode):
			ARGS[k] = str(v)
	for k, v in ARGS['package'].items():
		if isinstance(v, unicode):
			ARGS['package'][k] = str(v)

	job = qb.submit(ARGS)[0]

	return job

if __name__=='__main__':
	entries = []
	for versionpath in """N:/knerten4/footage/q066.0/shots/q066.0_s015.0/output_render/main-v005/q066.0_s015.0-main-v005-beauty.04101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s014.0/output_render/main-v004/q066.0_s014.0-main-v004-beauty.03901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v012/q066.0_s006.0-main-v012-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v012/q066.0_s007.0-main-v012-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s020.0/output_render/main-v005/q066.0_s020.0-main-v005-beauty.05501.exr
N:/knerten4/footage/takes/storyline_2017-26-04/2A_C3/master/SC2AS001/SC2AS001_1383640.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A023C003_160310_R10R/A023C003_160310_R10R_1116807.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A032C004_160314_R10R/A032C004_160314_R10R_1860830.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A052C005_160329_R10R/A052C005_160329_R10R_1272984.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A052C007_160329_R10R/A052C007_160329_R10R_1283298.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A054C011_160330_R10R/A054C011_160330_R10R_1233039.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A056C018_160331_R10R/A056C018_160331_R10R_1443165.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A056C019_160331_R10R/A056C019_160331_R10R_1452901.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/A069C013_160409_R10R/A069C013_160409_R10R_1232877.exr
N:/knerten4/footage/takes/storyline_2017-26-04/full_shots/B009C001_160303_R4OS/B009C001_160303_R4OS_1013193.exr
N:/knerten4/footage/takes/storyline_2017-26-04/54_2/master/SC54_2S002/SC54_2S002_1170131.exr
\\qbackup02\F\purgatory\N\knerten4\footage\q024.0\shots\q024.0_s638.0\output_render\custom_babyknerten_only-v005\q024.0_s638.0-custom_babyknerten_only-v005-beauty.61597.exr
N:/knerten4/footage/q008.0/shots/q008.0_s155.0/output_comp/v001/q008.0_s155.0_comp_v001.17092.exr
N:/knerten4/footage/q035.0/shots/q035.0_s959.0/output_render/main-v007/q035.0_s959.0-main-v007-beauty.98174.exr""".split('\n'):
		source = Path(versionpath).splitnum('%', join=True)
		dest = source.splitext()
		shotname = source.splitall()[5]
		dest = '{0}.jpeg'.format(*source.splitext())
		rvio = 'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe'
		entry = {'command': '"{rvio}" "{source}" -v -outsrgb -o "{dest}"'.format(**locals()),
		         'command_template': '"{rvio}" "{source} -v  -outsrgb -o "{dest}"',
		         'rvio': rvio,
		         'source': source.str,
		         'dest': dest,
		         'step': 'light',
		         'shotname': shotname,
		         'projectname': 'knerten4',
		         'output': str(dest)}
		entries.append(entry)

	submit_batch_command('create', 'knerten4', True, entries)