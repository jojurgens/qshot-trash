from __future__ import print_function
from qshot.qsix import basestring

__all__ = ['create_version', 'duplicate_version']

import os
from sqlalchemy.sql.expression import _BinaryExpression
import qshot
from qshot import Path
import qshot.config.tasks as _config_tasks
import qshot.sql.model as m
from . import _base

from qshot.config import default_projects

def create_version(project, shot, step, layer='main', filepath='',
				   code = '', master=None, status='', version_number=0,
						 source_in=0, source_out=0, head=0, tail=0,
				   audio=None, metadata=None, movie=True, **kwargs):
	project = _base.resolve('Project', project)
	filepath = Path(filepath)

	code = code or Path(filepath).stem

	if isinstance(version_number, basestring):
		try:
			version_number = int(version_number[1:])
		except:
			version_number = None

	path_relative = filepath.fslash.replace(Path(project.path_root).fslash, '')
	if project.path_unc:
		path_relative = path_relative.replace(Path(project.path_unc).fslash, '')
	if path_relative.startswith('/'):
		path_relative = path_relative[1:]

	# See if version already exists. Just do a match on project and name of
	# version - for shot versions, all names should be unique. If not, too bad

	versions = m.Version.find(m.Version.project_id==project.id,
							  m.Version.code==code)
	if len(versions)>1:
		#raise qshot.exc.UniqueNameError('More than one version named %s on project %s' % (code, project.code))
		print('Found more than one version named %s on project %s' % (code, project.code))
		version = versions[0] # whatev
		for v in versions[1:]:
			v.code += ' DUPLICATE'
	elif versions:
		version = versions[0]
	else:
		shot =  _base.resolve('Shot', shot, project=project)
		version = m.Version(code     = code,
							name     = code.replace(shot.code+'_', ''),
							project  = project,
							shot     = shot,
							sequence = shot.sequence,
							step     = step,
							layer    = layer,
							size     = None,
							version_number = version_number,)
		version.add_to_session()

	filetypes = (version._filetypes or '').split(',')
	filetypes.append('mov')
	_filetypes = ','.join(sorted(set([ft.lower() for ft in filetypes if ft])))

	#path_movie = filepath.replace(project.path_root, '').replace(project.path_unc, '')
	#if path_movie.startswith('/'):
	#	path_movie = path_movie[1:]
	"""# from 3.0:
		data = dict(
		#code = filepath.stem,
		#project = project,
		#shot = shot,
		#master = master,
		#length = length,
		status = status,
		source_in = source_in,
		source_out = source_out,
		length = source_out - source_in + 1,
		head = head,
		tail = tail,
		master = master,
		#path_root = filepath.parent.fslash.replace(project.path_root, ''),
		path_movie = filepath.replace(project.path_root, '').replace(project.path_unc, ''),
		version_number = version_number,
		_filetypes = filetypes
		)
	"""
	if audio:
		audio = audio.replace(project.path_root, '').replace(project.path_unc, '')
		if audio.startswith('/'):
			audio = audio[1:]

	loc = locals()
	data = dict((k, loc[k]) for k in ['master', 'source_in', 'source_out', 'audio',
									  '_filetypes', 'status', 'head', 'tail',
									  'step', 'layer', 'version_number'])
	data['length'] = source_out - source_in + 1

	if metadata:
		data['_metadata'] = str(metadata)
	if movie:
		filedate = filepath.modified().datetime
		data['oldest'] = filedate
		data['newest'] = filedate
		data['movie_date'] = filedate
		data['size'] = filepath.size_bytes()
		data['path_movie'] = path_relative
	data.update(kwargs)

	for k, v in data.items():
		if version[k] != v and v not in (None, ''):
			try:
				version[k] = v
			except:
				version
	version.commit()
	return version

def add_movie_to_version(version, filepath, metadata=None, update_version=True,
						 overwrite_metadata=False, commit=True, echo=False):
	def PRINT(x):
		if echo:
			print(x)
	filepath = Path(filepath)
	filetypes = (version._filetypes or '').split(',')
	filetypes.append(filepath.ext2)
	filetypes = ','.join(sorted(set([ft.lower() for ft in filetypes if ft])))

	path_root = Path(version.project.path_root).fslash
	path_unc  = Path(version.project.path_unc).fslash
	filepath2 = filepath.fslash.replace(path_root, '').replace(path_unc, '')
	if filepath2.startswith('/') and not filepath2.startswith('//'):
		filepath2 = filepath2[1:]

	changes = {}
	mov_date = filepath.modified().datetime
	for k, v in (('_filetypes', filetypes),
				 ('path_movie', str(filepath2)),
				 ('movie_date', mov_date)):
		if version[k] != v:
			PRINT('Change %s - new: %s, version: %s' % (k, v, version[k]))
			changes[k] = v
		else:
			PRINT('No change on %s - %s/%s' % (k, v, version[k]))

	if version.newest:
		changes['movie_outdated'] = version.newest > mov_date

	if metadata:
		if version._metadata and not overwrite_metadata:
			version_metadata = eval(version._metadata)
			version_metadata.update(metadata)
			#version._metadata = str(version_metadata)
			changes['_metadata'] = str(version_metadata)
		else:
			#version._metadata = str(metadata)
			changes['_metadata'] = str(metadata)
	# serverversion for previous playblast system
	"""
	if metadata.get('mov_conversion', {}).get('movfix'):
		tags= (version.tagstr or '').split('#')
		tags.append('movfix')
		changes['tagstr'] = '#'.join(sorted(set(tags)))
	"""

	if echo:
		print('\ncommit: %s' % commit)
		print('\nchanges:')
		import pprint
		pprint.pprint(changes)
	if commit and changes:
		for k, v in changes.items():
			PRINT('set Version.%s=%s' % (k, v))
			version[k] = v
		PRINT('commit')
		version.commit()
	return changes

def extract_edit_info(version, separator=''): # ove to reader?
	from qshot.lib.edl import f2t
	data = dict(
	    code     = version.code,
	    v_in     = version.source_in,
	    v_out    = version.source_out,
	    tc_v_in  = f2t(version.source_in),
	    tc_v_out = f2t(version.source_out),
	    v_length = version.length
	)
	if 'shot' in version:
		v,s = version, version.shot
		data.update(dict(s_in        = s.cut_in,
		                 s_out       = s.cut_out,
		                 edit_in     = s.edit_in,
		                 edit_out    = s.edit_out,
		                 tc_edit_in  = f2t(s.edit_in or 0),
		                 tc_edit_out = f2t(s.edit_out or 0),
		                 tc_s_in     = f2t(s.cut_in or 0),
		                 tc_s_out    = f2t(s.cut_out or 0)))
		# Print both shot and version in/out when frame ranges are different
		text = \
		    """{code}
Shot/Version Start: {s_in}/{v_in} - {tc_s_in} / {tc_v_in}
Shot/Version End:   {s_out}/{v_out} - {tc_s_out} / {tc_v_out}
Shot Edit In:       {edit_in} - {tc_edit_in}
Shot Edit Out:      {edit_out} - {tc_edit_out}""".format(**data)
		if v.length is not None \
		   and s.cut_duration is not None \
		   and v.length != s.cut_duration:
			text += '\n\tShot/Version Length: {0}/{1} - DIFFERENCE: {2}'.format(s.cut_duration, v.length,
			                                                                    (v.length-s.cut_duration))
		else:
			text += '\n\tLength: %s' % s.cut_duration
	else:
		# Version & shot have same in/out, so print something simpler
		text = \
		    """{code}
Version Start:  {v_in} - {tc_v_in}
Version End:    {v_out} - {tc_v_out}
Version Length: {v_length}""".format(**data)

	if separator:
		text += '\n'+separator*50
	return text

def sort_by_step(versions, master_only=False):
	"""Sorts ``versions`` by step order (lowest to highest), then by date (oldest to newest).
	If `master_only`, only returns master versions."""
	by_step = {}
	for v in versions:
		if master_only and not v.master:
			continue
		if v.step:
			step = _config_tasks.STEPS3.get('Shot', step=v.step)
			by_step[(step, v.newest)] = v
	response = [by_step[x] for x in sorted(by_step.keys())]
	# return v
	return response

def duplicate_version(version, shot, commit=True):
	"""
	Duplicate of `api.duplicate.duplicate_version` and `api.version.duplicate_version`
	This function is used by *C:\qvisten_pipeline\qshit-dev\qshot\editorial\modify_shots.py*.
	It will be deprecated. With vengeance.
	"""
	from qshot.api._base import resolve
	from qshot.sql.model import Version
	version = resolve('Version', version)
	shot    = resolve('Shot', shot)

	new_version = Version(version.code+'_duplicate')
	for c in Version.columns(relationships=False):
		if c not in Version._duplicate['exclude']:
			new_version[c] = version[c]

	new_version.code = version.code+'_duplicate'
	new_version.shot = shot
	new_version.project = shot.project
	new_version.sequence = shot.sequence

	if commit:
		new_version.commit()
	return new_version


