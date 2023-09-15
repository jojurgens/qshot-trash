from __future__ import print_function
from qshot.qsix import map2
__all__ = ['create_cutlist', 'create_playlist']

import os, time
import datetime as dt
import json

if __name__=='__main__':
	import _qshot_bootstrap
	_qshot_bootstrap.setup_logging(loglevel=1)

import qshot
from qshot import constants as c
from qshot import Path, api
from qshot.sql.model import Sequence, Shot, Playlist, PlayItem, Version, Cutlist, CutItem
from qshot.sql.helpers import print_query
from qshot import loggers
LOG = loggers.getLogger(__name__)

def create_cutlist(name, project, sequence, shots, versions,
                   revision_number = 1,
                   paths = None, # type: qshot.editorial.import_edit.paths.EditPaths
                   add_to_session = True,
                   commit = True):
	args = locals().copy()
	return _create_list(list_type='Cutlist', **args)

def create_playlist(name, project, sequence, shots, versions,
                    revision_number = 1,
                    paths = None, # type: qshot.editorial.import_edit.paths.EditPaths
                    add_to_session = True,
                    commit = True):
	args = locals().copy()
	return _create_list('Playlist', **args)

def _create_list(list_type, name, project, sequence, shots, versions,
                 revision_number = 1,
                 paths = None, # type: qshot.editorial.import_edit.paths.EditPaths
                 add_to_session = True,
                 commit = True):
	LOG.info("create_list {list_type} '{name}'")
	if list_type=='Playlist':
		LIST, ITEM = Playlist, PlayItem
	else:
		LIST, ITEM = Cutlist, CutItem

	project = api.resolve_one('Project', project,
	                          precommit=c.precommit_true)
	sequence = api.resolve_one('Sequence', sequence, project=project,
	                           precommit=c.precommit_false)
	add_to_session = add_to_session or commit

	if not shots:
		shots = Shot.find(Shot.project_id==project.id,
		                     Shot.sequence_id==sequence.id,
		                     order_by=Shot.cut_in,
		                     precommit=c.precommit_false)
	if not shots:
		return None

	LOG.debug('Resolved {0}, {1} - {lenshots} shots, {lenversions} versions'
	          .format(project, sequence, lenshots=len(shots), lenversions=len(versions)))

	items = []
	for i, shot in enumerate(shots):
		version = versions.get(shot.id)
		if version:
			versiondata = version.__dict__
		else:
			versiondata = {}
		if not versiondata.get('code'):
			versiondata

		item_args = dict(
		    code       = versiondata.get('code', shot.code),
		    project    = project,
		    shot       = shot,
		    sequence   = sequence,
		    version    = version,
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
		    duration   = shot.cut_duration,
		    data       = ''
		)
		if isinstance(shot.cut_data, dict):
			item_args['data'] = json.dumps(shot.cut_data)

		if list_type=='Playlist':
			item_args['code'] = versiondata.get('code', shot.code)
			item_args['link_type'] = 'Version'
		else:
			item_args['code'] = shot.code

		_check_column_names(ITEM, item_args)
		LOG.debug('Creat ITEM {code}'.format(**item_args))

		item_record = ITEM(**item_args)
		if add_to_session:
			item_record.add_to_session(commit=False)
		items.append(item_record)

		LOG.debug('Create ITEM {code}'.format(**item_args))

	list_args = dict(
	    code = name.replace(' ', '_').lower(),
	    name = name,
	    project = project,
	    shots = shots,
	    status = 'rdy',
	    sequences = [sequence],
	    versions = list(versions.values()),
	    _thumbnail = items[0]._thumbnail,
	    duration = sum([x.duration for x in items])
	)
	if list_type=='Playlist':
		list_args['play_items'] = items
	else:
		list_args['cut_items'] = items
		list_args['revision_number'] = revision_number
		if paths:
			for k in ('audio', 'edl', 'xml', 'movie'):
				if paths.get(k):
					list_args[k] = paths[k]
				if paths.get(k+'_date'):
					list_args[k+'_date'] = paths[k+'_date']

	_check_column_names(LIST, list_args)
	LOG.info("Create {list_type} '{code}' ({count} items)"
	         .format(list_type=list_type, code=list_args['code'], count=len(items)))

	list_record = LIST(**list_args)
	if add_to_session:
		list_record.add_to_session(commit=commit)

	ids = ([x.id for x in list_record.play_items]
	       if list_type=='Playlist'
	       else [x.id for x in list_record.cut_items])

	LOG.info('Created {count} {what}Items: {ids}'
	         .format(count=len(ids),  what=list_type.split('List'),
	                 ids=','.join(map2(str, ids))))
	LOG.info('Created {}'.format(list_record))

	return list_record


def _check_column_names(table, args):
	columns = table.columns()
	for k in sorted(args):
		if k not in columns:
			print('Unknown column: %s.%s' % (table.__tablename__, k))


if __name__=='__main__':
	IMPORT_DIR = (r'N:\sabeltann\editorial\qshot_import\animatic3.5'
		          r'\{SEQNAME}_animatic3.5_v{VERSION:03d}')
	#create_cutlist({'code': 'sabeltann'}, 'q014.0', 1)
	seqs = Sequence.find(Sequence.projectname=='sabeltann')
	for seq in seqs[0:]:
		print(seq.code)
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
		playlist, cutlist = create_cutlist(seq.project, seq, shots=None,
		                                   revision_number=1, paths=paths)
