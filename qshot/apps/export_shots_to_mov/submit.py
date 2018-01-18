import datetime as dt
import sys
import pprint

sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_3')
import qb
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
    print 'SYS.ARGV:', sys.argv
    if len(sys.argv)==1:
        raise RuntimeError('Command arguments error')
    index = int(sys.argv[1])
    print 'Run job %i of %i' % (index+1, len(BATCH_COMMANDS))

    entry = BATCH_COMMANDS[index]
    if entry['delete_existing']:
        delete_existing_files(entry['delete_existing'])

    pprint.pprint(entry)
    print '-'*80
    print 'Writing '+entry['output']

    parentdir = os.path.dirname(entry['output'])
    if not os.path.exists(parentdir):
        os.mkdir(parentdir)

    process = subprocess.Popen(entry['command'])
    print 'RESULT:', process.communicate()

    print '-'*80
    print 'Finished %i of %i' % (index+1, len(BATCH_COMMANDS))
    print 'COMMAND:', entry['command']
    print entry['output']
    sys.exit(0)""".replace('DELETE_EXISTING',DELETE_EXISTING)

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

	[{'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2017-03-22\\22\\caff8770-0f4a-11e7-ae77-180373326c4f.rv  -outfps 25  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\knerten4\\editorial\\sequences\\q001.0\\shots\\shoot\\q001.0_s001.0_shoot.mov"',
	  'movie': 'N:/knerten4/editorial/sequences/q001.0/shots/shoot/q001.0_s001.0_shoot.mov',
	  'movie_date': datetime.datetime(2017, 3, 22, 22, 57, 46, 2),
	  'shot_code': u'q001.0_s001.0',
	  'shot_id': 30446L,
	  'version_code': u'q001.0_s001.0_shoot_SC1A_2S001',
	  'version_id': 67498L},
	"""
	print("submit_batch_command('{what}', '{projectname}', qube={qube}, entries=<{num} commands>)"
	      .format(num=len(entries), **locals()))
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
			#'name': 'pyCmdrange_test_%s' % dt.datetime.now(),
			'agenda':    qb.genchunks(1, range_str),
			'agenda_timeout': 60,
			#'retrysubjob':    5,
			#'retrywork':      5,
			#'prod_shot':     entry['shot_code'],
			#'prod_dept':     'comp',
			#'label':         UUID,
			#'hosts': 'rb25,Stasjon78',
			'cpus':           instances,
			'prototype':     'pyCmdrange',
			'priority':      20,
			'prod_show':     projectname,
			#'prod_shot':     entry['shot_code'],
			#'label':         UUID,
			'groups':        'rvio',
			'omitgroups':    'sm',#['sm','hq'][projectname=='solan2'],# yeah yeah watev
			'kind':          'rvio',
			'notes':         '\n'.join([x['output'] for x in entries]),
			#'hosts': 'rb25,Stasjon78',
			'reservations':  'host.processors=1+,global.rvio=1',
			'package' : {
				'cmdline':          str(('%s %s QB_FRAME_NUMBER extra_argument_test'
				                         % (qshot.PYTHON,batchfile))),
				'prototype':       'cmdrange',
				#'instances':        instances,
				'priority':         30,
				'padding':          0,
				'range':            range_str,
				'regex_errors':     rconfig.get_regex_errors('rvio'),
				'regex_highlights': rconfig.regex_highlights['rvio'],
				'regex_outputPaths': rconfig.regex_outputPaths['rvio'],
				'_SUBMITTED_FROM': str(__file__),
				'_QSHOT_VERSION': str(qshot.__detailed_version__)
			}
		}
		job = qb.submit(ARGS)[0]
		print("# Submit batch file to Qube: '%s'" % batchfile)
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
	entries = [{'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2015-09-07\\13\\a58041f0-5557-11e5-b998-d4bed993c8ff.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\hakkebakke\\editorial\\sequences\\q022.0\\shots\\animatic\\q022.0_s007.0_animatic.mov"',
		        'output': 'N:/hakkebakke/editorial/sequences/q022.0/shots/animatic/q022.0_s007.0_animatic.mov',
		        'movie_date': None,
		        'shot_code': u'q022.0_s007.0',
		        'shot_id': 25643L,
		        'version_code': u'q022.0_animatic1_v001',
		        'version_id': 38640L},
		       {'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2015-09-07\\13\\a5815361-5557-11e5-a12c-d4bed993c8ff.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\hakkebakke\\editorial\\sequences\\q022.0\\shots\\animatic\\q022.0_s008.0_animatic.mov"',
		        'output': 'N:/hakkebakke/editorial/sequences/q022.0/shots/animatic/q022.0_s008.0_animatic.mov',
		        'movie_date': None,
		        'shot_code': u'q022.0_s008.0',
		        'shot_id': 25644L,
		        'version_code': u'q022.0_animatic1_v001',
		        'version_id': 38641L},
		       {'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2015-09-07\\13\\a58264cf-5557-11e5-a8f8-d4bed993c8ff.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\hakkebakke\\editorial\\sequences\\q022.0\\shots\\animatic\\q022.0_s009.0_animatic.mov"',
		        'output': 'N:/hakkebakke/editorial/sequences/q022.0/shots/animatic/q022.0_s009.0_animatic.mov',
		        'movie_date': None,
		        'shot_code': u'q022.0_s009.0',
		        'shot_id': 25645L,
		        'version_code': u'q022.0_animatic1_v001',
		        'version_id': 38642L},
		       {'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2015-09-07\\13\\a5837640-5557-11e5-b6a0-d4bed993c8ff.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\hakkebakke\\editorial\\sequences\\q022.0\\shots\\animatic\\q022.0_s010.0_animatic.mov"',
		        'output': 'N:/hakkebakke/editorial/sequences/q022.0/shots/animatic/q022.0_s010.0_animatic.mov',
		        'movie_date': None,
		        'shot_code': u'q022.0_s010.0',
		        'shot_id': 25646L,
		        'version_code': u'q022.0_animatic1_v001',
		        'version_id': 38643L}]
	submit_batch_command('create', 'hakkebakke', True, entries)