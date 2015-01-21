import qshot.reader2 as r2
from qrender import config as rconfig
import qshot.programs.rv.rv as qrv
from qshot import Path


def export_sequence_quicktimes():
	reload(r2)
	LOG = []
	seqs = r2.GET_FUCKSHIT('Sequence', 'knutsen', None, joinedload=None)
	jobs, playlists = [],[]
	for seq in seqs:
		#if seq['code']!='q002.0':
		#	continue #Qf7x@m
		for step in ('layout','anim','render','comp','sim','date'):
			seqname = seq['code']
			#if seqname!='q005.0':
			#	continue
			output = Path(('N:/knutsen/editorial/sequences/{seqname}/'
		                  '{seqname}_{step}.mov').format(**locals()))

			#try:
			options, playlist = qrv.get_playlist_from_shotlist(None, [seq],
		                                                   PAGE_TYPE='Sequence',
		                                                   STEP_when_called_from_another_script=step,
		                                                   OPTIONS=_OPTIONS)
##			except Exception as :
##				LOG.append('Skip %s %s' % (seqname, step))
##				print 'SKIP', seqname, step
##				continue
			playlists.append(playlist)
			version_dates = sorted([x['_version']['newest'] for x in playlist if x['_version']])
			if not version_dates:
				LOG.append('No versions: %s %s' % (seqname, step))
				print 'No versions on %s %s' % (seqname, step)
				continue
			if output.exists():
				if version_dates[-1] < output.modified().datetime:
					print 'Up to date: ',output
					LOG.append('Up to date: %s %s' % (seqname, step))
					continue
##				print output
##				print version_dates[-1].strftime('%Y-%m-%d %H.%M.%S')
##				print output.modified().datetime.strftime('%Y-%m-%d %H.%M.%S')
##			continue

			print 'CONVERT', output
			LOG.append('CONVERT: %s %s' % (seqname, step))
			rv = qrv.Rv(playlist,  outfps=24, **options)
			session = rv.playlist.save_session()
			cmd = rv.playlist.rvio_command(output, tempname=False)

			ARGS = {
		        'name': 'knutsen %s_%s (rvio) cron' % (seqname, step),
		        'cpus': 1,
		        'groups': 'rvio', # yeah yeah watev
		        'prototype': 'cmdline',
		        'priority': 40,
		        'reservations': 'host.processors=1+,global.rvio=1',
		        #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
		        'package': {'-o':         cmd.output,

		                    '-codec':     cmd.codec,
		                    '-quality':   cmd.quality,
		                    '-outfps':    cmd.outfps,
		                    #'-overlay':   self._get_overlay(frameburn),# temp hack

		                    '-rthreads':  cmd.rthreads,
		                    '-outgamma':  cmd.outgamma,
		                    '-outres':    cmd.outres,
		                    #'-v': 1,  # verbose
		                    #'-vv': 1, # very verbose
		                    'cmdline': str(cmd),
		                    'executable':        cmd.executable,
		                    'input':             'xxx',
		                    'rangeExecution':    'individual',
		                    'simpleCmdType':     'RV (rvio)',
		                    'regex_errors':      rconfig.get_regex_errors('rvio'),
		                    'regex_highlights':  rconfig.regex_highlights['rvio'],
		                    'regex_outputPaths': rconfig.regex_outputPaths['rvio']
		                    },
		        'drivemap': {
		            'K': '\\\\qftp.qvisten.no\\FTP-Root',
		            'N': '\\\\qFile01\\feature',
		            'Q': '\\\\qfile01\\series',
		            'P': '\\\\qfile01\\commercial',
		            'S': '\\\\qfile01\\pipeline',
		            'R': '\\\\qarchive01\\archive',
		            'U': '\\\\qlib\\Home\\jo',
		            'T': '\\\\qlib\\Felles',
		            'W': '\\\\qlicense\\RLMx64'
		        }
		    }
			for k, v in ARGS.items():
				if isinstance(v, unicode):
					ARGS[k] = str(v)
			for k, v in ARGS['package'].items():
				if isinstance(v, unicode):
					ARGS['package'][k] = str(v)

			job = apps_qube.submit(ARGS, print_=False)[0]
			jobs.append(job)
			#job = {'id': 2}
			LOG.append('Submitted: %i: %s' % (job['id'], cmd))
			print '\n%i: %s' % (job['id'], cmd)

	logfile.write('\n'.join(LOG))
	seq

def do_it():
	# set sys.path
	import os, sys, imp
	print 'PIKK OG PUNG'
	print os.getenv('USERNAME')
	print 'c', os.path.exists('c:/')
	print 's', os.path.exists('s:/')
	print 'n', os.path.exists('n:/')
	print 'p', os.path.exists('p:/')

	if not os.path.exists('s:/'):
		raise Exception('s is missing')

	try:
		print '\n'.join(sys.path)
		sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_current\qscripts')
		#sys.path.insert(0, r'C:\qvisten_pipeline\qscripts\qscripts')
		import apps.qube as apps_qube
		#sys.path.pop(0)
	except Exception as err:
		print 'SATANS ERROR'
		print repr(err)
		print sys.executable
		print 'c', os.path.exists('c:/')
		print 's', os.path.exists('s:/')
		print '\nsyspath after:'
		print '\n'.join(sys.path)

		#import apps.qube as apps_qube


	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
	# ------------------------------------------------------------------------------

	##try:
	##	import apps.qube as apps_qube
	##except Exception as err:
	##	#raise Exception('\n'.join(sys.path) + repr(err))
	##	sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\apps')
	##	try:
	##		import qube as apps_qube
	##	except:
	##		print '\n'.join(sys.path)
	##		raw_input('fuck fitte')
	logfile = Path(Path(__file__).parent,
		           'export_sequence_quicktimes/log.txt').append_date(now=True)
	logfile.write('hello')

	errorlogfile = Path(Path(__file__).parent,
		                'export_sequence_quicktimes/errors.txt').append_date(now=True)

	_OPTIONS = {u'audio_offset': 0,
		        u'format': u'proxy',
		        u'fullscreen': False,
		        u'play_audio': True,
		        'playback_range': {},
		        'max_width': 1280,
		        'max_height': 720,
		        u'quicktime': {u'auto_load': False,
		                       u'auto_play': True,
		                       u'loop': False,
		                       u'play_audio': True,
		                       u'play_with_quicktime': True,
		                       u'play_with_rv': True},
		        u'quicktime_in_rv': True,
		        u'rvpush': u'set',
		        u'session_beta': True}



	FILE = open(errorlogfile, 'a')
	sys.stderr = FILE
	export_sequence_quicktimes()
	if errorlogfile.size()==0:
		sys.stderr = None
		FILE.close()
		errorlogfile.remove()

if __name__=='__main__':
	do_it()
	sys.exit(0)