# -*- coding: utf-8-*-
# *
#   **
#      ***
#         This code is ugly as sin because refactor.
#            Will be cleaned up once we know it's stable - but keeping uglinness
#         for now in order to make diffing and blame easier
#      ***
#   **
# *

from __future__ import print_function, absolute_import, division

SAVED_NEW = []
import os, sys, time
import datetime # need this for eval
import socket
import warnings

import qshot
import _qshot_bootstrap
from qshot import Path
from qshot.sql.model import Version
import qshot.api._base as api
from qshot.lib.qpath import scandir
import qshot.sql.model as m
import qshot.thumbnail

import qshot.lib.qpath.file_sequence as file_sequence
from . filesystem_version import FileSystemVersion, get_path_template
from .helpers import CODE, handle_error, FILETYPES, _timing, _make_path_relative_HACK

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info

class ExtractAovError(Exception):
	pass

@_timing
def save_versions(projectdir,
                  filesystem_versions,
                  db_versions = None,
                  code = None,
                  name = None,
                  layer = None,
                  step = None,
                  project = None,
                  sequence = None,
                  shot = None,
                  take = None,
                  master = False,
                  rotate = 0,
                  commit = True,
                  isDragNDropHack = False):
	args = locals().copy()
	[args.pop(k) for k in ('projectdir', 'filesystem_versions', 'db_versions', 'step', 'isDragNDropHack')]
	del code, name, layer, project, sequence, shot, take, master, rotate

	db_versions2 = [v for v in db_versions if v.step in ('preview', 'render')]
	versions_on_disk = filesystem_versions
	db_versions_new = []
	db_versions_updated = []

	if not isinstance(db_versions, dict):
		# todo 2014-10-03 normalize, use some qpath.compare function?
		# fixed Alvaro bug (orphan versions)
		db_version_dict = {}
		for v in db_versions:
			if not v.path_base:
				LOG.debug('path_base not set on %s' % v)
			else:
				# 2022: key used to be all of path_base, but changing this to only
				# match on parent folder, since registered ilename may have changed
				# (beauty/main)
				parentdir = Path(v.path_base).parent.lower()
				parentdir2 =_make_path_relative_HACK(parentdir)
				#if parentdir in db_version_dict:
				#	#print(db_version_dict[parentdir])
				#	#print(v)
				#	raise Exception('Duplicate version: %s' % parentdir)
				db_version_dict.setdefault(parentdir2, [])
				db_version_dict[parentdir2].append(v)
		#dict((v.path_base.lower(), v) for v in db_versions)
	else:
		db_version_dict = db_versions
	del(db_versions)

	for v in versions_on_disk:
# Ugly refactor bonanza............................................................#
		save_versions_2(v, db_versions_new, db_versions_updated, projectdir,       #
		                step, args, db_version_dict)                               #
                                                                                   #
	x = save_versions_4(db_versions_new, db_versions_updated,                      #
	                    step, args['take'], commit)                                #
	return x                                                                       #
                                                                                   #
def save_versions_2(v, db_versions_new, db_versions_updated, projectdir,           #
			   step, args, db_version_dict,                                        #
			   ):                                                                  #
	# Refactoring this to a separate method, but keeping it inline weaved together #
	# with save_versions so that we can diff against older code"""                 #
	if 1:                                                                          #
# end Ugly refactor bonanza .......................................................#
		# Wy the fuck: FileSystemVersion has wrong path_root/path_base
		# v.path_root = N:/kardemommeby
		# v.path_base = feature/output/render/q003.0/shots/q003.0_s003.0/char1-v001/q003.0_s003.0-char1-v001.%05d.%s
		# fix later
		##v.path_root, v.path_base = _make_path_relative(projectdir, v.path_full)
		# todo 2014-10-03 normalize, use some qpath.compare function?

# Ugly refactor bonanza............................................................#
		save_versions_3(v, db_versions_new, db_versions_updated, projectdir,  #
							 step, args, db_version_dict)                          #
                                                                                   #
def create_new_version(v, db_versions_new, step, args):                            #
	# Separating one giant function into many, but keeping them weaved             #
	# into another in order to preserve diffing until done                         #
	code = args['code']; name = args['name']; layer = args['layer'];               #
	project = args['project']; sequence = args['sequence']    #                    #
	shot = args['shot']; take = args['take']                                       #
	v.metadata.update({                                                            #
		'projectname': args['project'].code,                                       #
		'shotname': args['shot'].code                                              #
		})                                                                         #
	if 1:                                                                          #
		if 1:                                                                      #
# end Ugly refactor bonanza .......................................................#
			# 2015-02-27: only set code,layer,step,project shot etc on NEW versions
			##if isDragNDropHack:
			##	code = Path(versions_on_disk[0].files[0]).splitnum('%', True).name
			##	name = code
			##	layer = 'unknown'
			name, code, layer = args['name'],args['code'],args['layer']
			if (name,code,layer) == (None, None, None):
				name, code, layer = CODE(v.metadata['projectname'], step,
				                         v.metadata['shotname'], v.path_base)
			db_version_args = dict(code = code,
			                       name = name,
			                       layer = layer,
			                       step = step,
			                       project = project,
			                       sequence = sequence,
			                       shot = shot,
			                       take = take)
			db_version = Version(**db_version_args)
			db_version.__NEW__ = True
			db_versions_new.append(db_version)

			LOG._important(("CREATE VERSION: code='{code}', layer='{layer}', step='{step}',"
			               " project='{project.code}', shot='{shot.code}', take={take}")
			              .format(**db_version_args))
			del(db_version_args)

			#if commit:
			Version.session.add(db_version)
			return db_version

# Ugly refactor bonanza...........................................................#
def save_versions_3(v, db_versions_new, db_versions_updated, projectdir,     #
						 step, args, db_version_dict):                            #
	# Separating one giant function into many, but keeping them weaved            #
	# into another in order to preserve diffing until done                        #
	fv = v # changing to this, but want to preserve as much diff as possible      #
	rotate = args['rotate']                                                       #
	sequence, shot = args['sequence'], args['shot']                               #

	parentdir = Path(fv.path_base).parent.lower()
	parentdir2 = _make_path_relative_HACK(parentdir) #2022-08 fix
	db_version = db_version_dict.get(parentdir2)                                   #

	if db_version and len(db_version)>1:                                          #
		qshot.report_message('Diplicate version: %s' % fv.path_full)                                             #
		return
	elif db_version:                                                              #
		db_version = db_version[0]                                                #
                                                                                  #

	if 1:                                                                         #
		BEFORE = {}
		if db_version is None:                                                    #
			db_version = create_new_version(fv, db_versions_new, step, args)       #
		else:                                                                     #
			BEFORE = db_version.DATA.copy()                                       #
                                                                                  #
			CHANGED_PATH = (fv.path_base.lower()!=db_version.path_base.lower()    #
							and Path(db_version.path_base).parent.lower()==parentdir)
			if CHANGED_PATH:                                                      #
				qshot._BREAKPOINT                                                 #
			else:                                                                 #
				qshot._BREAKPOINT # no path change                                #
# end Ugly refactor bonanza ......................................................#


			LOG._important('UPDATE VERSION %s' % db_version)
			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

		##if fv.path_base == db_version.path_base:
		##	return
		##if 'beauty' not in db_version.path_base:# and 'beauty' in fv.path_base:
		##	return
		##print('%s\n%s' % (db_version.path_base, fv.path_base))
		version_args = dict(
						source_out   = fv.end,
						_errors      = ','.join(fv.errors),
						length       = fv.length,
						missing_frameranges = v.missing_frameranges,
						path_base    = fv.path_base,
						source_in    = fv.start,
						size         = fv.size,
						rotate       = rotate
						)
		if isinstance(fv.filetypes, (list, tuple)):
			# New bug in 3.7.2 or 3.7.3
			version_args['_filetypes'] = ','.join(fv.filetypes)
		else:
			version_args['_filetypes'] = fv.filetypes

		if db_version.path_movie and 'mov' not in version_args['_filetypes']:
			version_args['_filetypes'].append('mov')

		UPDATES = []
		if not sequence and shot:
			if db_version.sequence_id != shot.sequence_id:
				version_args['sequence_id'] = shot.sequence_id
				UPDATES.append(['sequence_id', shot.sequence_id])

		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			# old bugfix - what the hell is this for
			del(version_args['sequence'])

		if v.dates['newest']: # str(v.dates['newest']).split('.')[0], str(db_version.newest)
			if not db_version.newest \
			   or (v.dates['newest'].strftime('%Y-%m-%d %H.%M.%S')\
				   != db_version.newest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.newest = v.dates['newest']
				UPDATES.append(('newest', v.dates['newest']))

		if v.dates['oldest']: # str(v.dates['oldest']).split('.')[0], str(db_version.oldest)
			if not db_version.oldest \
			   or (v.dates['oldest'].strftime('%Y-%m-%d %H.%M.%S')\
				   != db_version.oldest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.oldest = v.dates['oldest']
				UPDATES.append(('oldest', v.dates['oldest']))

		if 1:
			if v.render_passes:
				passes = ','.join(sorted(v.render_passes.keys()))
			else:
				passes = ''
			if db_version._render_passes != passes:
				# todo: Something has changed with sm render passes (X1, X2)
				if not (str(db_version._render_passes).startswith('X')\
				        and passes in ('',None)):
					if db_version._render_passes not in (None,'') \
					   or passes not in ('',None):
						UPDATES.append(('render_passes', passes))
						db_version._render_passes = passes

		if db_version._filetypes in ('exr', 'jpg') and fv.filetypes==[u'exr', u'jpg']:
			# 2022 shithack
			db_version.REFRESH_FUCKING_THUMBNAIL = True

		for key, value in version_args.items():
			if key in ('_errors', '_filetypes'):
				if isinstance(value, (list, tuple)):
					raise TypeError(k)
				if db_version[key] != value\
				   and not (not db_version[key] and not value):
					db_version[key] = value
			else:
				value_db = db_version[key]
				if value_db != value:
					db_version[key] = value
					if key != 'master'\
					   and (value not in (None,'') or value_db not in (None,'')):
						UPDATES.append((key,value))

		if UPDATES and db_version.id:
			keys_values = ['%s=%s' % (key,value) for (key,value) in sorted(UPDATES)]
			if not db_version.__NEW__:
				LOG._important('UPDATED %s' % db_version)
			LOG.info('    %s' % ', '.join(keys_values))

		AFTER = {}
		for k, v in BEFORE.items():
			#if k=='path_root' and v in ('N:/kardemommeby/feature', 'N:/heltsuper/feature'):
			#	db_version.path_root = ''
			if v!= db_version[k]:
				AFTER[k] = (v, db_version[k])
		if AFTER:
			print('UPDATED VERSION:\n %s' % db_version)
			import pprint
			print(pprint.pformat(AFTER))
			TAG = 'pathfix-03.16'#-round2'
			#if TAG in db_version.tagstr:
			#	db_version.tagstr
			if 'path_base' in AFTER and TAG not in db_version.tagstr:
				if db_version.tagstr and db_version.tagstr!='beauty':
					db_version.tagstr += '#'+TAG
				else:
					db_version.tagstr = TAG
			_add_scan_metadata(db_version, AFTER)
			qshot._BREAKPOINT

	#[save_versions_2(v, db_versions_new, db_versions_updated) for v in filesystem_versions]
	# *************************************************************************
def _add_scan_metadata(db_version, data):
	from qshot.lib.qpath.pathstr import size_pretty
	if 'size' in data:
		data['size'] = (
		    size_pretty('', data['size'][0]) if data['size'][0] else None,
		    size_pretty('', data['size'][1]) if data['size'][1] else None)
	if 'path_base' in data:
		data['filenames'] = (
		    Path(data['path_base'][0]).name if data['path_base'][0] else None,
		    Path(data['path_base'][1]).name if data['path_base'][1] else None)
		# some new bug, boohoo
		data['filenames'] = sorted(set(data['filenames']))
		data.pop('path_base')
	if db_version._metadata:
		metadata = eval(db_version._metadata)
		metadata['scan'] = data
	else:
		metadata = {'scan': data}
	db_version._metadata = unicode(metadata)
	return metadata


def save_versions_4(db_versions_new, db_versions_updated, step, take, commit):
	LOG.info('save_versions_4 %s %s %s' % (step, take, commit))
	versions = db_versions_new + db_versions_updated
	if not versions:
		return [],[]
	if db_versions_new:
		set_master(versions, step, take)

	versions_wo_dimensions = [v for v in versions if not v.width]
	from qshot.entities.version.mediainfo import set_version_info
	for v in versions_wo_dimensions:
		set_version_info(v)

	if commit:
		Version.session.commit()
	if db_versions_new:
		SAVED_NEW.extend(db_versions_new)

##		LOG.info('\n'.join(['[SCAN_VERSIONS] Created %s' % v for v in db_versions_new]))

	return db_versions_new, db_versions_updated

def set_master(versions, step, take=None, commit=False):
	shot_ids = [v.shot_id for v in versions]
	shot_ids = [v.shot_id for v in versions if v.shot_id is not None]
	if len(set(shot_ids)) > 1:
		raise qshot.exc.ArgumentError('Versions belong to more than one shot')

	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()

	if step == 'render':
		exclude = ('purge','purged','omt','missing')
		# todo, master per layer
		found_master = False
		current_master = None
		main_versions = [v for v in versions if v.layer == 'main']
		extra_layers = [v for v in versions if v.layer != 'main']

		if any([v.master is True for v in extra_layers]):
			for v in extra_layers:
				LOG.info('set_master: Version is master, but is not master layer: %s' % v)
				v.master = False
		if all([v.status in ('purge','purged','omt','missing') for v in main_versions])\
		   and not any([v.master for v in main_versions]):
			if main_versions:
				LOG.info('set_master: All master layer versions are purge/omit; use last one: %s' % v)
				# silly man, maybe there ISNT any main folder - knutsen q087.0_s029.0
				main_versions[0].master = True
				if commit:
					Version.commit()
			else:
				LOG.info('set_master: Found no master versions on shot %s' % versions[0].shot_id)

			return

		for v in main_versions:
			if v.layer == 'main':
				if v.status in ('purge','purged','omt','missing'):
					if v.master:
						LOG.info('set_master: Unset master on version with status %s: %s)' % (v.status,v))
				else:
					if found_master:
						if v.master is True:
							LOG.info('set_master: Unset old master on %s; new master is %s' % (v, current_master))
							v.master = False
					else:
						# first decent version
						# todo: check length
						if v.master in (False, None):
							LOG.info('set_master: Set MASTER: %s' % v)
							v.master = True
						found_master = True
						current_master = v
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			# Always set master version to the main take.
			try:
				versions[0].master = take.main
			except:
				LOG.info('set_master: Failed to set version.master to Take.main (%s)' % take.main)
			#if 'anim1' in versions[0].code or step=='comp':
			#	versions[0].master = True
		elif v.step=='sim':
			versions[0].master = None
		else:
			if not versions[0].master:
				versions[0].master = True # hnggggh, takes
	if commit:
		Version.commit()

def set_master(versions, step, take=None, commit=False):
	shot_ids = [v.shot_id for v in versions]
	shot_ids = [v.shot_id for v in versions if v.shot_id is not None]
	if len(set(shot_ids)) > 1:
		raise qshot.exc.ArgumentError('Versions belong to more than one shot')

	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()

	if step == 'render':
		exclude = ('purge','purged','omt','missing')
		# todo, master per layer
		found_master = False
		current_master = None
		main_versions = [v for v in versions if v.layer == 'main']
		extra_layers = [v for v in versions if v.layer != 'main']

		if any([v.master is True for v in extra_layers]):
			for v in extra_layers:
				LOG.info('set_master: Version is master, but is not master layer: %s' % v)
				v.master = False
		if all([v.status in ('purge','purged','omt','missing') for v in main_versions])\
		   and not any([v.master for v in main_versions]):
			if main_versions:
				LOG.info('set_master: All master layer versions are purge/omit; use last one: %s' % v)
				# silly man, maybe there ISNT any main folder - knutsen q087.0_s029.0
				main_versions[0].master = True
				if commit:
					Version.commit()
			else:
				LOG.info('set_master: Found no master versions on shot %s' % versions[0].shot_id)

			return

		for v in main_versions:
			if v.layer == 'main':
				if v.status in ('purge','purged','omt','missing'):
					if v.master:
						LOG.info('set_master: Unset master on version with status %s: %s)' % (v.status,v))
				else:
					if found_master:
						if v.master is True:
							LOG.info('set_master: Unset old master on %s; new master is %s' % (v, current_master))
							v.master = False
					else:
						# first decent version
						# todo: check length
						if v.master in (False, None):
							LOG.info('set_master: Set MASTER: %s' % v)
							v.master = True
						found_master = True
						current_master = v
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			print('ssdksjkdjskdj')
			print(take)
			# Always set master version to the main take.
			try:
				versions[0].master = take.main
			except:
				LOG.info('set_master: Failed to set version.master to Take.main (%s)' % take.main)
			#if 'anim1' in versions[0].code or step=='comp':
			#	versions[0].master = True
		elif v.step=='sim':
			versions[0].master = None
		else:
			if not versions[0].master:
				versions[0].master = True # hnggggh, takes
	if commit:
		Version.commit()