import os, time
import datetime as dt

if __name__=='__main__':
	import _qshot_bootstrap
	_qshot_bootstrap.setup_logging(1)

import qshot
from qshot import constants as c
from qshot import Path, api
from qshot.sql.model import Sequence, Shot, Playlist, PlayItem, Version, Cutlist, CutItem
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.reader_new as read4
import qshot.loggers2 as loggers

LOG = loggers.getLogger(loggers.getLogName(__file__))

IMPORT_DIR = (r'N:\sabeltann\editorial\qshot_import\animatic3.5'
              r'\{SEQNAME}_animatic3.5_v{VERSION:03d}')

def create_cutlist(project, sequence, shotlist=None,
                   version_number = 1,
                   paths = None,
                   commit_each = False):
	LOG.info('create_cutlist {project}, {sequence}')
	project = api.resolve_one('Project', project)
	sequence = api.resolve_one('Sequence', sequence, project=project)

	if not shotlist:
		shotlist = Shot.find(Shot.project_id==project.id,
		                     Shot.sequence_id==sequence.id,
		                     order_by=Shot.cut_in,
		                     precommit=c.precommit_false)
	if not shotlist:
		return None, None

	versionlist = read4.add_master_version_to_shot(shotlist)
	versionlist = Version.find(Version.id.in_([v['id'] for v in versionlist.values()]),
	                        precommit=c.precommit_false)
	versionlist = dict((v.shot_id, v) for v in versionlist)

	LOG.debug('Project: %s' % project)
	LOG.debug('Sequence: %s' % sequence)
	LOG.debug('%i shots' % len(shotlist))
	LOG.debug('%i versions' % len(versionlist))

	playitems = []
	cutitems = []
	for i, shot in enumerate(shotlist):
		version = versionlist.get(shot.id)
		if version:
			versiondata = version.__dict__
		else:
			versiondata = {}
		if not versiondata.get('code'):
			versiondata

		playitem_args = dict(
		    code       = versiondata.get('code', shot.code+' (no version)'),
		    project    = project,
		    shot       = shot,
		    sequence   = sequence,
		    version    = version,
		    link_type  = 'Version',
		    _thumbnail = versiondata.get('_thumbnail', ''),
		    order      = (i+1)*100,
		    cut_in     = shot.cut_in,
		    cut_out    = shot.cut_out,
		    edit_in    = shot.edit_in,
		    edit_out   = shot.edit_out,
		    source_in  = versiondata.get('source_in'),
		    source_out = versiondata.get('source_out'),
		    audio      = shot.audio,
		    audio_offset = shot.audio_offset,
		    duration   = shot.cut_duration
		)
		____check_column_names(PlayItem, playitem_args)

		LOG.debug('Creat PlayItem {code}'.format(**playitem_args))
		playitem = PlayItem(**playitem_args)
		if commit_each:
			playitem.add_to_session(True)
			LOG.debug('Commited {0}'.format(playitem))
		playitems.append(playitem)

		cutitem_args = playitem_args.copy()
		cutitem_args.pop('link_type')
		cutitem_args['play_item'] = playitem
		____check_column_names(CutItem, cutitem_args)

		LOG.debug('Creat PlayItem {code}'.format(**playitem_args))
		cutitem = CutItem(**cutitem_args)
		if commit_each:
			cutitem.add_to_session(True)
			LOG.debug('Commited {0}'.format(cutitem))
		cutitems.append(cutitem)

	playlist_args = dict(
	    code = '%s_edit_v%03d' % (sequence.code, version_number),
	    name = '%s_edit_v%03d' % (sequence.code, version_number),
	    project = shotlist[0].project,
	    shots = shotlist,
	    playlist_type = 'Editorial',
	    #description = 'Auto imported - based on current state of Qshot shotlist before switching to new editorial versioning system',
	    status = 'rdy',
	    sequences = [shotlist[0].sequence],
	    versions = versionlist.values(),
	    play_items = playitems,
	    _thumbnail = playitems[0]._thumbnail,
	    duration = sum([x.duration for x in playitems])
	)
	____check_column_names(Playlist, playlist_args)

	LOG.info('Create playlist {0} ({1} items)'.format(playlist_args['code'], len(playitems)))
	playlist = Playlist(**playlist_args)
	if commit_each:
		LOG.debug('Commited {0}'.format(playlist))
		playlist.add_to_session(True)

	cutlist_args = playlist_args.copy()
	[cutlist_args.pop(k) for k in ('playlist_type',)]
	for k in ('audio', 'edl', 'xml', 'movie'):
		if paths.get(k):
			cutlist_args[k] = paths[k]
		if paths.get(k+'_date'):
			cutlist_args[k+'_date'] = paths[k+'_date']

	cutlist_args['playlist'] = playlist
	cutlist_args['cut_items'] = cutitems
	cutlist_args['revision_number'] = version_number
	____check_column_names(Cutlist, cutlist_args)

	LOG.info('Create Cutlist {0} ({1} items)'.format(cutlist_args['code'], len(cutitems)))
	cutlist = Cutlist(**cutlist_args)

	cutlist.add_to_session(True)
	LOG.debug('Commited {0}'.format(cutlist))

	if not commit_each:
		LOG.debug('Commited {0}'.format(playlist))
		LOG.debug('Commited CutItems {0}'.format(
		    ','.join(map(str, [x.id for x in cutlist.cut_items]))))
		LOG.debug('Commited PlayItems {0}'.format(
		    ','.join(map(str, [x.id for x in playlist.play_items]))))

	return playlist, cutlist

def ____check_column_names(table, args):
	columns = table.columns()
	for k in sorted(args):
		if k not in columns:
			print('Unknown column: %s.%s' % (table.__tablename__, k))


if __name__=='__main__':
	#create_cutlist({'code': 'sabeltann'}, 'q014.0', 1)
	seqs = Sequence.find(Sequence.projectname=='sabeltann')
	for seq in seqs[0:]:
		print seq.code
		import_dir = IMPORT_DIR.format(SEQNAME=seq.code,  VERSION=1)
		# hacketi hop
		paths = {
			'audio': import_dir + r"\%s_animatic3.5_v001.wav" % seq.code,
			'movie': import_dir + r"\%s_animatic3.5_v001_stb.mov" % seq.code,
			'edl':   import_dir + r"\%s_animatic3.5_v001.edl" % seq.code,
			'xml':   import_dir + r"\%s_animatic3.5_v001.xml" % seq.code,
		    'banana_burger': 'wsdwudwiwsdwidwioudwiue2wi9ue23e9u23'
		}
		for k, path in paths.items():
			path = Path(path)
			if path.exists():
				paths[k+'_date'] = path.modified().datetime
			else:
				paths[k+'_date'] = None
		playlist, cutlist = create_cutlist(seq.project, seq, shotlist=None,
		                                   version_number=1, paths=paths)
