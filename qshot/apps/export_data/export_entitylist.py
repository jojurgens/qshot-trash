"""
Provides data in the same format as when exporting CSV from gui.
Not really used or tested much...
"""

if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import time
import datetime as dt
import json
from qshot.qsix import unicode
import qshot
from qshot import Path as Qpath
from qshot import api
from qshot import constants as c
from qshot.sql.model import Asset, Sequence, Shot
from qshot.gui.readers import summaries

class Exporter(object):
	entity_type = ''
	entity_columns = None
	task_columns = ('id', 'step', 'usernames', 'status', 'bid_days',
					c.TASK_WORKED, 'days_adjust', c.TASK_REMAIN) # same as qgrid/stuff/copy_data.py
	steps = None
	_filepath_template = (r'C:\qvisten_pipeline\qshot_dump\csv_export'
						 r'\{projectname}-{datetime}\{projectname}-{entity_type}.{filetype}')

	def __init__(self, projectname):
		self.projectname = projectname
		self.entities = None
		self.data = None
		self._headers = self.entity_columns[:]
		self._timing = []
		self.export_filepath = ''
		self._started = time.time()
		self._datetime = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		for st in self.steps:
			self._headers.extend(['%s/%s' % (st, k) for k in self.task_columns])

	def fetch(self):
		tm = time.time()
		self.entities = api.find(self.entity_type, projectname=self.projectname)
		isinstance(self.entities, api.EntityList)
		self.tasks = self.entities.tasks
		self.tasks._get_work()
		self._timing.append(('Fetch data', time.time()-tm))
		return self.entities

	def serialize(self):
		if not self.entities:
			self.fetch()
		tm = time.time()
		rows = []
		for ent in self.entities:
			row = self._make_row(ent)
			self.add_task_columns(ent, row)
			rows.append(row)
		self.data = rows
		self._timing.append(('serialize', time.time()-tm))
		return rows

	def _make_row(self, ass):
		row = {}
		for k in self.entity_columns:
			row[k] = self._serialize_column(k, ass)
		return row

	def _serialize_column(self, colname, entity):
		if colname=='date_time':
			return self._datetime
		if colname=='_note_count':
			try:
				return eval(entity._note_count)['open']
			except:
				return 0
		if colname=='tagstr':
			taglist = sorted(entity.tagstr.split('#'), key=lambda x: x.lower())
			return ', '.join(taglist)
		return entity[colname]

	def add_task_columns(self, entity, row):
		for st in self.steps:
			tasks = [t for t in entity.tasks if t['step']==st]
			if tasks:
				if len(tasks)>1:
					raise ArithmeticError('multitask')

				if qshot.__version__.startswith('4'):
					taskdata = tasks[0].DATA.copy() # multitask
				else:
					taskdata = tasks[0].__dict__.copy()

				if taskdata['status'] in ('apr', 'fin', 'wish'):
					# Tiny hack for Kenneth - set remaining to 0 when task is done
					taskdata[c.TASK_REMAIN] = 0

				for k in self.task_columns:
					value = taskdata[k]
					if isinstance(value, float):
						if str(value).endswith('.0'):
							value = str(value).split('.')[0]
						else:
							value = round(value, 11)
					task_key = '%s/%s' % (st, k)
					row[task_key] = value
			else:
				placeholder = {'%s/%s' % (st, k): '' for k in self.task_columns}
				row.update(placeholder)

	def csv(self):
		if not self.data:
			self.serialize()
		tm = time.time()
		headers = self.entity_columns[:]
		for st in self.steps:
			headers.extend(['%s/%s' % (st, k) for k in self.task_columns])

		text = ['\t'.join(headers)]
		for row in self.data:
			row_values = []
			for k in headers:
				value = row[k]
				if value is None:
					value = ''
				row_values.append(unicode(value))
			text.append('\t'.join(row_values))
		self._timing.append(('Encode CSV', time.time()-tm))
		return '\n'.join(text)

	def json(self):
		if not self.data:
			self.serialize()
		tm = time.time()
		data = json.dumps(self.data, indent=4, sort_keys=True, default=str)
		self._timing.append(('Encode Json', time.time()-tm))
		return data

	def write(self, filetype='csv', path='', append_date=True):
		if filetype=='csv':
			text = self.csv()
		elif filetype=='json':
			text = self.json()
		else:
			raise NotImplemented(filetype)

		tm = time.time()
		if not path:
			path = output_path(filetype=filetype, append_date=append_date)

		self.export_filepath = Qpath(path)
		self.export_filepath.write(text)

		self._timing.append(('Write file', time.time()-tm))
		return self.export_filepath

	def output_path(self, entity_type='', projectname='', datetime=None,
					filetype='', append_date=True, template=''):
		template = template or self._filepath_template
		path = Qpath(template.format(filetype = filetype,
									entity_type = entity_type or self.entity_type,
									datetime = datetime or self._datetime,
									projectname = projectname or self.projectname))
		if append_date:
			pth, ext = path.splitext()
			path = Qpath(pth + '-%s%s' % (datetime or self._datetime, ext))
		return path

	def report(self, detailed_timing=False):
		if self.export_filepath:
			print('Exported %s' % self.export_filepath)
		if detailed_timing:
			for k, v in self._timing:
				print('{:<14}{:.2f}'.format(k+':', v))
		print('%i entities, %i tasks' % (len(self.entities), len(self.tasks)))
		print('Total time: {:.2f} seconds'.format(time.time() - self._started))


class AssetExporter(Exporter):
	entity_type = 'Asset'
	entity_columns = ['code', 'id', 'date_time', 'type', 'subtype', 'tagstr',
					  'used_in_shots', 'path', 'url']
	steps = ['design', 'model', 'look', 'cloth', 'groom', 'shapes', 'assfx', 'rig', 'setdress']

	def fetch(self):
		super(AssetExporter, self).fetch()
		self.entities._get_shotinfo(inject=True)
		return self.entities

	def _serialize_column(self, colname, entity):
		if colname=='used_in_shots':
			return entity.shotinfo['shot_count']
		elif colname=='frames_used':
			return entity.shotinfo['screen_time']
		else:
			return super(AssetExporter, self)._serialize_column(colname, entity)

class SequenceExporter(Exporter):
	entity_type = 'Sequence'
	entity_columns = ['code', 'id', 'date_time', 'title', 'current_step',
					  'production_order', 'sequence_type', 'tagstr', 'cut_duration',
					  'seconds', 'shot_count', '_note_count', 'location',
					  'time_of_day', 'char_names', 'description']
	steps = ['editorial', 'animatic', 'layout', 'block', 'anim', 'anim2d',
	         'cache_anim', 'assetsim', 'vfx', 'light', 'preview', 'render', 'comp']

class ShotExporter(Exporter):
	entity_type = 'Shot'
	entity_columns = ['code', 'id', 'date_time', 'tagstr', '_assets',
					  'priority', '_version_latest']
	steps = ['editorial', 'layout', 'block', 'anim', 'anim2d', 'cache_anim',
			 'assetsim', 'vfx', 'light', 'preview', 'render', 'comp']

	def fetch(self):
		super(ShotExporter, self).fetch()
		self.entities.assets

	def _serialize_column(self, colname, entity):
		if colname=='_version_latest':
			return ''
		if colname=='_assets':
			assets = []
			# chars first, the sets, props, and the rest
			for typ in ('char', 'set', 'prop', 'vehicle'):
				assets.extend(sorted([x.code for x in entity.assets if x.type.lower()==typ]))
			assets.extend(sorted([x.code for x in entity.assets if x.code not in assets]))
			return ', '.join(assets)
		return super(ShotExporter, self)._serialize_column(colname, entity)


def export_entitylist(entity_type, projectname, filetype='csv', outpath='',
                      write=True, append_date=True):
	entity_type = entity_type.capitalize()
	exporters = {
	    'Asset': AssetExporter,
	    'Sequence': SequenceExporter,
	    'Shot': ShotExporter
	}
	exporter = exporters[entity_type](projectname)
	exporter.serialize()
	if write:
		exporter.write(filetype, outpath, append_date)
	isinstance(exporter, Exporter)
	return exporter

def _get_exporter(entity_type):
	exporter_classes = {
	    'Asset': AssetExporter,
	    'Sequence': SequenceExporter,
	    'Shot': ShotExporter
	}
	return exporter_classes[entity_type.capitalize()]

if __name__=='__main__':
	now =  dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

	exporters = []
	if len(sys.argv) > 1:
		projectname = sys.argv[1]
	else:
		projectname = 'kutoppen3'

	if len(sys.argv)==3:
		entity_types = sys.argv[2].split(',')
	else:
		entity_types = ['Asset', 'Sequence', 'Shot']

	for typ in entity_types:
		typ = typ.capitalize()
		exporter_class = _get_exporter(typ)
		exporter = exporter_class(projectname)
		outpath = exporter.output_path(datetime=now, append_date=True, filetype='csv')

		exporter = export_entitylist(typ, projectname, write=True,
									 outpath = outpath)

		exporter.report(detailed_timing=True)
		print('.' * 80)
		exporters.append(exporter)

	Qpath(exporters[0].export_filepath).selectfile()
	print('Done')
	time.sleep(1)