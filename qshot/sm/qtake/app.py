# -*- coding: utf-8 -*-
from __future__ import print_function
__all__ = ['Qtake', 'iter_slates']

import json
from datetime import datetime

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot import constants as c
from qshot import api, Path
import qshot.sm.slatepaths as slatepaths
import qshot.programs.dragon.commands as dragon_commands
import qshot.sm.dragonframe.xml_write_grini as xml_write_grini
import qshot.sm.dragonframe.xml_write as xml_write_krsand
from qshot import loggers2

class QtakeError(Exception):
	pass

class Qtake(object):
	_log = loggers2.getLogger(__name__+'.Qtake')
	def __init__(self, slate):
		self.slate = slate

	def __repr__(self):
		address = hex(int(id(self)))
		rpr = super(Qtake, self).__repr__().split(' object')
		return '%s (%s) object%s' % (rpr[0], self.slate['code'], rpr[1])

	def paths(self, layer='Beauty', takenum=1, local_shoot=None, moved=None, oslo=None):
		if local_shoot is None:
			local_shoot = self.slate['local_shoot']
		if moved is None:
			moved = self.slate['moved']
		#if moved:
		#	local_shoot = False
		if layer and not isinstance(layer, basestring):
			layer, takenum = layer['layer'], layer['takenum']
		return slatepaths.SlatePaths(self.slate, layer=layer,
									takenum=takenum, local_shoot=local_shoot,
									moved=moved, oslo=oslo)
	_get_slate_paths = paths


	#def paths_local(self, layer='', takenum=1, local_shoot=False, moved=False):
	#	if moved:
	#		local_shoot = False
	#	if layer and not isinstance(layer, basestring):
	#		layer, takenum = layer['layer'], layer['takenum']
	#	elif not takenum:
	#		takenum = 1
	#	return slatepaths.SlatePaths(self.slate, layer=layer,
	#								takenum=takenum, local_shoot=True,
	#								moved=moved, oslo=False)
    #
	#def paths_server(self, layer='', takenum=1, oslo=True):
	#	if layer and not isinstance(layer, basestring):
	#		layer, takenum = layer['layer'], layer['takenum']
	#	elif not takenum:
	#		takenum = 1
	#	return slatepaths.SlatePaths(self.slate, layer=layer,
	#								takenum=takenum, local_shoot=False,
	#								oslo=oslo)

	def paths_table(self, local_shoot=False):
		paths = self._get_slate_paths(local_shoot=local_shoot)
		return slatepaths.paths_table(paths)

	def create_take(self, layer, takenum, create_db=True, create_files=True, xml_version=1):
		self._log.info('Create take %s %i (local shoot: %s)'
		               % (layer, takenum, self.slate['local_shoot']))
		#if sorted(self.slate.keys()) ==  ['_sa_instance_state', 'DATA', 'ID']

		slate = api.resolve('Slate', self.slate)
		self._log.debug('Using %s' % _entity_hash(slate))
		# TODO: Extract this to a separate script/method

		paths = self._get_slate_paths(layer, takenum,
		                              local_shoot=self.slate['local_shoot'])
		self._log.debug('Scene dir: %s' % paths.scene_dir)

		# test database connection here, BUT MAKE IT WORK ANYWAY!!!
		if paths['xml'].exists():
			raise QtakeError('Take already exists')

		# Create a scene folder (xxx.dgn), with the default DragonFrame folder structure.
		#create_take_folder(paths=paths)
		paths['exposure_dir'].mkdir()

		# Write take.xml
		if xml_version==0:
			xml_write_grini.create_xsheet(slate.projectname, paths['xml'], xml_version)
		else:
			xml_write_krsand.create_xsheet(slate.projectname, paths['xml'], xml_version)
		self._log.debug('Created %s' % paths['xml'])
		#if isinstance(result, Exception):
		#	return # huh?

		take_code = '%s_%s-t%s' % (slate.code, layer, takenum)#api.take.get_code(shot.code, layer, takenum)
		take = api.create_take(project = slate.project,
							   code = take_code,
							   slate = slate,
							   shots = slate.shots,
							   layer = layer,
							   takenum = takenum,
							   status = 'rdy',
							   #sequence = shot.sequence,
							   #add_to_session = add_to_session,
							   #commit = commit,
							   #return_entity = False,
							   #**data)
							   )
		self.write_take_jsonfile(slate, take, paths)
		self._log.info('Created take %s' % _entity_hash(take))
		return take

	def write_take_jsonfile(self, slate, take, paths):
		# json data. will clean this up
		if isinstance(slate, dict):
			from qshot.sql.model import Slate
			slate = Slate.find_one(Slate.id==slate['id'])
		takedata = {
			'layer':     take['layer'],
			'takenum':   take['takenum'],
			'animator':  slate['animator'],
			'lens':      slate['lens'],
			'aperture':  slate['aperture'],
			'camera':    slate['camera'],
			'setup':     slate['setup'],
			'hdri':      slate['hdri'],
			'rotate':    slate['rotate'],
			'project':   _entity_hash(slate.project),
			'slate':     _entity_hash(slate),
			'shots':     _entity_hash(slate.shots),
			'take':      _entity_hash(take),
			'created':   datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
			'lighting_camera':  slate['lighting_camera'],
			'camera_assistant': slate['camera_assistant'],
			'qshot_version':    qshot.__version__
			}
		if qshot.HOSTNAME=='joju':
			return
		# Write the qshot.json metadata file
		metafile = Path(paths['xml']).parent / 'qshot.json'
		if not metafile.parent.exists():
			metafile.parent.mkdir()
		with open(metafile, 'w') as f:
			json.dump(takedata, f, indent=4, sort_keys=True)
		self._log.debug('Wrote json file to %s' % metafile)

	def update_slate(self, **values):
		self._log.info(unicode(values))
		slate = api.find_one('Slate', id=self.slate['id'], map_entity=True)

		changes = {}
		for k in sorted(values.keys()):
			if k not in slate:
				print('No', k)
				continue
			guiValue, dbValue = values[k], slate[k]

			# ..................................................................
			# Hackfix for ugly bug that makes values disappear from the slate
			if dbValue not in (None, '') and guiValue in (None, ''):
				msg = (u'Tried setting empty value on %s (%s&%i)'
				       % (k, slate.code, slate.id))
				self._log.warn(msg); print(msg)
				qshot.report_message(msg)
				continue

			if guiValue=='x':
				guiValue = ''
			elif guiValue==-1:
				guiValue = None
			# ..................................................................

			# Add current column/value to list of changes if it's diferent from the
			# corresponding value on slate
			if (dbValue != guiValue
			    and not (guiValue in ('', None) and dbValue in ('', None))
				and not (guiValue==0 and dbValue is None)):
				msg = (u"Change %s from '%s' to '%s'" % (k, dbValue, guiValue))
				self._log.info(msg); print(msg)
				changes[k] = guiValue
				slate.setattr(k, guiValue)

		if changes:
			# Update database
			msg = ('Commit {count} change{s} on {code}/{id}: {changes}'
			      .format(count=len(changes), changes=changes,
			              s='' if len(changes)==1 else '', **slate))
			self._log.debug(msg); print(msg)

			changes.update({'entity_type': 'Slate', 'id': slate.id})
			self.slate.update(changes)
			slate.commit()

			self.slate = api.find_one('Slate', id=self.slate['id'], map_entity=False)

			if any([k in changes for k in ('lens', 'camera', 'setup', 'hdri', 'rotate')]):
				self.update_take_metadata_files()
			return changes
		else:
			return False

	def update_take_metadata_files(self, takes=None, dry_run=False):
		"""
		Updates the lens and camera info on all takes in slate if this is
		canged by user in QTake gui.

		This reads the existing json files and writes new ones if any data
		has changed (as long as ``dry_run`` is False)"""
		# This overlaps with some of the stuff that is run by create_take(),
		# but don't wanna risk changing too much at this point
		from copy import deepcopy
		takes = takes or self.fetch_takes()
		all_changes = {}

		for take in takes:
			changed = {}
			paths = self._get_slate_paths(take['layer'], take['takenum'])
			metafile = Path(paths['xml']).parent / 'qshot.json'
			if not metafile.exists():
				print(u'Missing qshot.json: %s' % metafile)
				self.write_take_jsonfile(self.slate, take, paths)
				continue

			with open(metafile, 'r') as f:
				takedata = json.load(f)
			takedata_orig = deepcopy(takedata)

			for k in ('camera', 'lens', 'setup', 'hdri', 'rotate',
					  # None critical stuff - but might as well update that too:
					  'animator', 'aperture', 'lighting_camera', 'camera_assistant'):
				old, new = takedata.get(k), self.slate[k]

				if (old != new
					and not (old in ('', None) and new in ('', None))
					and not (old in (None, '') and new in (0, '0') and k=='aperture')):
					print(u'%s - update qshot.json %s: %s > %s'
						  % (take['code'], k, old, new))
					takedata[k] = new
					changed[k] = (old, new)
			if changed:
				all_changes[take.id] = {
					'take': take,
					'changes': changed,
					'jsonfile': metafile,
					'orginal_data': takedata_orig
				}
				takedata.setdefault('changes', [])
				changed['changes'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
				takedata['changes'].append(changed)

				if not dry_run:
					with open(metafile, 'w') as f:
						msg = 'Write %s' % metafile
						self._log.debug(msg); print(msg)
						json.dump(takedata, f, indent=4, sort_keys=True)
		return all_changes

	def set_take_status(self, status, takes):
		self._log.debug('Set status %s on %s' % _entity_hash(takes))
		ids = [t['id'] for t in takes if t['id']]
		takes = api.find('Take', id=ids, map_entity=True)
		for t in takes:
			t.setattr('status', status)
		changes = t._UPDATES.values()
		t.commit()
		return changes

	def fetch_takes(self, map_entity=True):
		takes = api.find('Take', slate_id=self.slate['id'], map_entity=map_entity)
		if not map_entity:
			takes = takes.execute()
			return takes._raw
		else:
			return takes

	def open_takedir(self, take):
		paths = self._get_slate_paths(take['layer'], take['takenum'])
		self._log.debug('Open takedir %s' % paths['take_dir'])
		paths['take_dir'].startfile()

	def open_setupdir(self, what):
		setupdir = r'N:/kardemommeby/feature/element'
		if what=='light':
			setupdir += r'/hdri/%s' % self.slate['hdri']
		else:
			setupdir += r'/unit_setups/%s' % self.slate['setup']
		if Path(setupdir).exists():
			Path(setupdir).startfile()
		else:
			raise OSError('Could not find %s' % setupdir)
		self._log.debug('Open open_setupdir %s' % setupdir)

	def create_mock_frame(self, layer, takenum):
		paths = self._get_slate_paths(layer, takenum)

		if not paths['take_dir'].exists():
			raise QtakeError('Create the take first')
			return

		img = dragon_commands.create_mock_frame(paths)
		print(img)

	def scan_takedirs(self, force=False, takes=None, days=None):
		"""Check files in Dragonframe take folder and update various data in QShot"""
		import qshot.sm.footage.scan_scene as scan_scene
		results = {
				'updated': [],
				'missing_folder': [],
				'no_files_found': [],
				'filecount_unchanged':[],
				'no_shots': []
			}
		if takes:
			if not isinstance(takes, (list, tuple)):
				takes = [takes]
		else:
			takes = self.fetch_takes()
		for take in takes:
			if (days
				and take.finished is not None
				and (datetime.now() - take.finished).days > days):
				continue
			print('%s - %s -  %s' % (take.code, take.status, take.finished))
			result = scan_scene.scan_takedir(take, force=force, return_refactor=True)
			results[result['result']].append(result['take'])
		self._scan_takedirs_result = results
		return results

	def get_missing_usds(self, takes=None):
		takes = takes or self.fetch_takes()
		missing = []
		small = []
		for take in takes:
			if take.layer.lower() not in ('beauty', 'track'):
				continue
			if take.retired:
				continue
			if not take.length_real:
				#print('Ignore %s' % take.code)
				continue
			if not take.status in ('rdy', 'omt', 'rej'):# and take.layer.lower()=='beauty':
				paths = self._get_slate_paths(take)
				usd_dir = paths.usd_file.parent
				if not usd_dir.exists():
					print('NO USD: %s (%s) - %s' % (take.code, take.finished, usd_dir))
					missing.append((take.started, take, self.slate, usd_dir))
				else:
					usdfiles = usd_dir.files('*.usd*')
					if not usdfiles:
						print('NO USD: %s (%s) - %s' % (take.code, take.finished, usd_dir))
						missing.append((take.started, take, self.slate, usd_dir))
					else:
						filesizes = [p.size_kb() for p in usdfiles]
						if not any([sz > 1 for sz in filesizes]):
							print('SMALL:  %s (%s) - %s' % (take.code, take.finished, usd_dir))
							small.append((take.started, take, self.slate, usd_dir))
		return missing, small

	def move_slate(self, where, widget=None, callback=None):
		from qshot.qt.QtGui import QMessageBox
		if where=='local':
			sourcedir = self.paths(local_shoot=False)
			destdir   = self.paths(local_shoot=True)
		else:
			sourcedir = self.paths(local_shoot=True)
			destdir   = self.paths(local_shoot=False)
		print(sourcedir)
		print(destdir)

		if not Path(sourcedir.scene_dir).exists() and Path(destdir.scene_dir).exists():
			msg = ("Could not find\n%s, but did find \n%s.\n\nPlease check that the Local Shoot"
			       " checkbox is set correctly") % (sourcedir.scene_dir, destdir.scene_dir)
			QMessageBox.warning(widget, 'Possible wrongness', msg, QMessageBox.Ok)

		current_status = self.slate['status']
		self.update_slate(status='moving')

		from qshot.qt.qthelpers import widgetInDialog
		from window import MoveSlateWidget
		dlg = widget._moveDialog = widgetInDialog(widget, MoveSlateWidget,
	                                              ['/MOVE',
		                                           sourcedir.scene_dir,
		                                           destdir.scene_dir,
		                                           '/S',
		                                           '/NP'])
		dlg.widget.finished.connect(lambda: self._move_done(where, current_status, callback))
		dlg.resize(700, 500)
		dlg.show()
		dlg.setWindowTitle('Move Slate')
		dlg.widget.run()


	def _move_done(self, where, current_status, callback):
		self.update_slate(status = current_status,
		                  local_shoot = where=='local',
		                  moved = where!='local')
		if callback:
			callback(self.slate)


def _entity_hash(entity):
	return qshot._entity_hash(entity, include_projectname=False)

def iter_slates(projectname='kardemommeby'):
	slates = api.find('Slate', projectname=projectname)
	for sl in slates:
		yield Qtake(sl)



##if __name__=='__main__':
##	def _set_tags(entity, what):
##		if what not in entity.tagstr:
##			tags = slate.tagstr.split('#')
##			tags.append(what)
##			entity.tagstr = '#'.join(tags)
##
##	missing, small = [], []
##	for slate in iter_slates():
##		if 'q666' in slate.slate.seqnames:
##			continue
##		slate_missing, slate_small = slate.get_missing_usds()
##		if slate_missing:
##			missing.extend(slate_missing)
##		if slate_small:
##			small.extend(slate_small)
##
## 	missing.sort()
##	for (finished, take, slate, usdpath) in missing:
##		takename = take.code
##		machine = take.machine
##		if 'beauty' in takename.lower() or 'track' in takename.lower():
##			usdpath = usdpath.bslash
##			print('{finished}  -  {machine}\n    {takename}\n    {usdpath}\n'.format(**locals()))
##			_set_tags(slate, 'usd_missing')
##		_set_tags(take, 'usd_missing')
##
## 	small.sort()
##	for (finished, take, slate, usdpath) in small:
##		takename = take.code
##		machine = take.machine
##		if 'beauty' in takename.lower() or 'track' in takename.lower():
##			usdpath = usdpath.bslash
##			print('{finished}  -  {machine}\n    {takename}\n    {usdpath}\n'.format(**locals()))
##			_set_tags(slate, 'usd_small')
##		_set_tags(take, 'usd_small')
##
##	slate.commit()

def _check_usds():
	import time
	tm = time.time()
	missing, small = [], []
	for sl in iter_slates():
		slate_missing, slate_small = sl.get_missing_usds()
		if slate_missing:
			missing.extend(slate_missing)
		if slate_small:
			small.extend(slate_small)
	print('Did shitbang in %02f' % (time.time()-tm))
	missing

if __name__=='__main__':
	import time
	tm = time.time()
	for sl in iter_slates():
		sl.scan_takedirs(days=1)
	print('Did shitbang in %02f' % (time.time()-tm))

##	from qshot.sql.model import Slate, Take
##	for slate in Slate.find(Slate.status=='apr'):# apr=approved
##		for t in slate.takes:
##			if t.status not in ('apr', 'rej', 'omt'): # approved, rejected, omit
##				if Take.length_real == 0:
##					t.status = 'omt'
##				else:
##					t.status = 'apr'
##	Slate.commit()