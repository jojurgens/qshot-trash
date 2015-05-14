import os, datetime, time
from qshot.qt import QtCore, QtGui
import qshot._config as CONFIG
import qshot.qgrid.columns
import qshot.qgrid.data
import qshot.qgrid.delegates
from qshot.gui.thumbnail import thumbnail_path
import qshot.sql.base as base


class FilmStripColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype':   'filmstrip',
	    'code':       'thumbnail',
	    'name':       'thumbnail',
	    'nicename':   'Thumbnail',
	    'FANCY_NEW':  True
	}
	def __init__(self, *args, **kwargs):
		super(FilmStripColumn, self).__init__(*args, **kwargs)

ThumbnailColumn = FilmStripColumn
TIMING = {
    'count': 0,
    'calls': 0,
    'all': 0,
    'extract': 0
}
TIMING = None
class FilmStripCell(qshot.qgrid.data.Cell):
	_lazy = True
	def __init__(self, *args, **kwargs):
		super(FilmStripCell, self).__init__(*args, **kwargs)
		try:
			viewType = self.controller.viewManager.currentViewType
		except:
			viewType = 'error'

		if self._rowSourceData.get('entity_type')=='Assetfisle':
			self.set_data()
		elif self._rowSourceData['_thumbnail']:
			del(self.value)

#		if self.isLazy() and len(self.sourceData)>50 and viewType=='gridView':


	def __getattr__(self, key):
		if key=='value':
			return self.set_data()
		super(FilmStripCell, self).__getattr__(key)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		if key =='value':
			return self.set_data()
		return super(FilmStripCell, self).__getitem__(key)

	def set_data(self):
		if TIMING:
			tm = time.time()
			TIMING['count'] += 1
			TIMING['calls'] += 1
		value = self._row_sourcedata.get('_thumbnail')
		#if value=='deferred':
		#	return None

		if not value:
			self.value, self.value_display, self.value_sort = {},'',''
			return {}
		else:
			tmx = time.time() if TIMING else None
			self.value = base.extract_thumbnail(value, force=True)
			self.value_display = str(value).replace(',',',\n\t')
			if TIMING:
				TIMING['extract'] += time.time()-tmx

		self.friendly_sort_hack()

# HERE'S THE SUCKER THAT WAS CAUSING THE GODDAMN SLOWDOW
##		if self.isLazy():
##			self.requestRefreshCallback()

		if TIMING:
			TIMING['all'] += time.time()-tm
			if TIMING['count'] % 100 == 0:
				print '\nTHUMB CALLS:  ',round(TIMING['calls'], 3)
				print '\nTHUMB EXTRACT:',round(TIMING['extract'], 3)
				print '\nTHUMB ALL:    ',round(TIMING['all'], 3)
				TIMING['count'] = 0


	def friendly_sort_hack(self):
		"""Magic sort when clicking thumbnail header. maybe deprecate"""
		d = self._rowSourceData
		if d.get('SORT_FIELD'):
			self.value_sort = d['SORT_FIELD']
			return
		entity_type = d.get('entity_type')


		if entity_type == 'Shot':
			#if '%s_%i' in self.value:
			self.value_sort = '%s/%s/%s' % (d['projectname'],d['seqname'],d['code'])
		elif entity_type=='Asset':
			type, subtype, code = d['type'], d['subtype'], d['code']
			if not subtype:
				subtype = 'zzz'
			self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
##			try:
##				self.value_sort = '{type}/{subtype}/{code}'.format(**locals())
##			except UnicodeEncodeError:
##				#from qlib.helpers import unicode_hack
##				#code = unicode_hack(code)
##				self.value_sort = u'{type}/{subtype}/{code}'.format(**locals())
		elif entity_type=='Project':
			type, name = d['project_type'], d['name']
			if not type:
				type = 'zzz'
			self.value_sort = u'{type}/{name}'.format(**locals())
		elif entity_type=='User':
			active = d['active'] or False
			working, name = ('b','a')[active], d['code']
			self.value_sort = u'{working}/{name}'.format(**locals())
		elif 'projectname' in d:
			self.value_sort = '%s/%s' % (d['projectname'],d['code'])
		else:
			self.value_sort = d['code']
		return self.value_sort

ThumbnailCell = FilmStripCell

##class TaskFilmStripCell(ThumbnailCell):
##	_lazy = False # todo - doesnt work with ImageDelegate
##
##	def set_data(self):
##		value = self._row_sourcedata.get('_thumbnail')
##		if not value:
##			return super(FilmStripCell, self).set_data()
##		if value:
##			if isinstance(value, basestring):
##				value = eval(value.replace('Path(','('))
##
##			# temp hack fixing
##			if isinstance(value['filmstrip_sizes'], str):
##				value['filmstrip_sizes'] = \
##					map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
##			if isinstance(value['thumbnail_sizes'], str):
##				value['thumbnail_sizes'] = \
##					map(int, [x for x in value['thumbnail_sizes'].split(',') if x])
##
####			display = '\n'.join(
####			for k,v in value.items():
####				display.append('%s%s' % (k.ljust(20),v))
##			self.value_display = str(value).replace(',',',\n\t')
##
##			value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##			                          for k,v in value.items() if k.startswith('filmstrip_'))
##			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##			                          for k,v in value.items() if k.startswith('thumbnail_'))
##			self.value = value
##
##		else:
##			value = None
##			value_display = ''
##		self.value_sort = self._row_sourcedata.get('code',
##		                        self.value.get('source') if self.value else 'XXX')

ThumbnailColumn._defaults['cellClass'] = ThumbnailCell
FilmStripColumn._defaults['cellClass'] = FilmStripCell