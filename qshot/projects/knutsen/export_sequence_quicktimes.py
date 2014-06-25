import apps.qube
import qshot.reader2 as r2
from qrender import config as rconfig
import qshot.programs.rv.rv as qrv
from qshot import Path

_OPTIONS = {u'audio_offset': 0,
            u'format': u'proxy',
            u'fullscreen': False,
            u'play_audio': True,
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

def export_sequence_quicktimes():
	reload(r2)
	seqs = r2.GET_FUCKSHIT('Sequence', 'knutsen', None, joinedload=None)
	jobs, playlists = [],[]
	for seq in seqs:
		for step in ('layout','anim','render','date'):
			seqname = seq['code']
			#if seqname!='q005.0':
			#	continue
			output = Path(('N:/knutsen/editorial/sequences/{seqname}/'
			              '{seqname}_{step}.mov').format(**locals()))

			try:
				options, playlist = qrv.get_playlist_from_shotlist(None, [seq],
				                                               PAGE_TYPE='Sequence',
				                                               STEP=step, OPTIONS=_OPTIONS)
			except:
				print 'SKIP', seqname, step
				continue
			playlists.append(playlist)
			version_dates = sorted([x['_version']['newest'] for x in playlist])
			if not version_dates:
				print 'No versions on', seqname
				continue
			if output.exists():
				if version_dates[-1] < output.modified().datetime:
					print 'Up to date: ',output
					continue
##				print output
##				print version_dates[-1].strftime('%Y-%m-%d %H.%M.%S')
##				print output.modified().datetime.strftime('%Y-%m-%d %H.%M.%S')
##			continue

			print 'CONVERT', output
			rv = qrv.Rv(playlist,  outfps=24, **options)
			session = rv.playlist.save_session()
			cmd = rv.playlist.rvio_command(output, tempname=False)

			ARGS = {
		        'name': 'knutsen %s_%s (rvio)' % (seqname, step),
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
		                }}
			for k, v in ARGS.items():
				if isinstance(v, unicode):
					ARGS[k] = str(v)
			for k, v in ARGS['package'].items():
				if isinstance(v, unicode):
					ARGS['package'][k] = str(v)

			job = apps.qube.submit(ARGS, print_=False)[0]
			jobs.append(job)
			print '\n%i: %s' % (job['id'], cmd)

	seq

if __name__=='__main__':
	export_sequence_quicktimes()