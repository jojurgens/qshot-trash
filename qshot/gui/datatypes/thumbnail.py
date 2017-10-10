import os, datetime
from qshot.qt import QtCore, QtGui
from qshot import _extract_thumbnail
import qshot.config as CONFIG
import qshot.qgrid.columns
import qshot.qgrid.data
import qshot.qgrid.delegates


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

class FilmStripCell(qshot.qgrid.data.Cell):
	_lazy = False
	def __init__(self, *args, **kwargs):
		super(FilmStripCell, self).__init__(*args, **kwargs)
		try:
			viewType = self.controller.viewManager.currentViewType
		except:
			viewType = 'error'

		if self.value == 'deferred' \
		   and self._rowSourceData.get('entity_type') != 'Task':
			del(self.value)

	def set_data(self):
		self.value = _extract_thumbnail(self._row_sourcedata, sql=True)
		if not self.value:
			self.value_display, self.value_sort = {},'','zzzzzz'
			return {}
		self.value_display = str(self.value).replace(',',',\n\t')
		self.friendly_sort_hack()
		if self.isLazy():
			self.requestRefreshCallback()

	def __UGLY_OLD_SET_DATA(self):
		value = self._row_sourcedata.get('_thumbnail')
		#if value=='deferred':
		#	return None

		if not value:
			self.value, self.value_display, self.value_sort = {},'','zzzzzz'
			return {}# super(FilmStripCell, self).set_data()
		else:
			self.value = value = base.extract_thumbnail(value, force=True) # __UGLY_OLD_SET_DATA

		#if value:
##		if isinstance(value, basestring):
##			value = eval(value.replace('Path(','('))

		# temp hack fixing
##		if '
##		if isinstance(value['filmstrip_sizes'], str):
##			value['filmstrip_sizes'] = \
##		        map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
##		if isinstance(value['thumbnail_sizes'], str):
##			value['thumbnail_sizes'] = \
##		        map(int, [x for x in value['thumbnail_sizes'].split(',') if x])

##			display = '\n'.join(
##			for k,v in value.items():
##				display.append('%s%s' % (k.ljust(20),v))
		self.value_display = str(value).replace(',',',\n\t')

##		value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##	                              for k,v in value.items() if k.startswith('filmstrip_'))
####		value['thumbnail'] = {}
####		value['thumbnail_source'] = {}
####		for k, v in value.items():
####			if 'source'
##
##
##		value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##	                              for k,v in value.items() if k.startswith('thumbnail_') and ')
		self.value = value
		#print value['thumbnail_path']
		self.friendly_sort_hack()
		if self.isLazy():
			self.requestRefreshCallback()
			#QtGui.QApplication.processEvents() # no no, crash

##		else:
##			value = None
####			value_display = ''
##		self.value_sort = self._row_sourcedata.get('code',
##		                        self.value.get('source') if self.value else 'XXX')

	def friendly_sort_hack(self):
		d = self._rowSourceData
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


	def __get_tooltip_no_dont_do_it(self):
		if 'version_latest' in self._rowSourceData.keys():
			import qshot.entities.version.summary as summary
			#return summary.get_tooltip(self._rowSourceData['version_latest'])
			v = self._rowSourceData['version_latest']
			return '<b>%s</b><br>Age %s' % (v['code'], v['_html_summary_data']['age'])


ThumbnailCell = FilmStripCell

class TaskFilmStripCell(ThumbnailCell):
	_lazy = False # todo - doesnt work with ImageDelegate

	def set_data(self):
		value = self._row_sourcedata.get('_thumbnail')
		if not value:
			return super(FilmStripCell, self).set_data()
		if value:
			if isinstance(value, basestring):
				value = eval(value.replace('Path(','('))

			# temp hack fixing
			if isinstance(value['filmstrip_sizes'], str):
				value['filmstrip_sizes'] = \
					map(int, [x for x in value['filmstrip_sizes'].split(',') if x])
			if isinstance(value['thumbnail_sizes'], str):
				value['thumbnail_sizes'] = \
					map(int, [x for x in value['thumbnail_sizes'].split(',') if x])

##			display = '\n'.join(
##			for k,v in value.items():
##				display.append('%s%s' % (k.ljust(20),v))
			self.value_display = str(value).replace(',',',\n\t')

			value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
			                          for k,v in value.items() if k.startswith('filmstrip_'))
			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
			                          for k,v in value.items() if k.startswith('thumbnail_'))
			self.value = value

		else:
			value = None
			value_display = ''
		self.value_sort = self._row_sourcedata.get('code',
		                        self.value.get('source') if self.value else 'XXX')

ThumbnailColumn._defaults['cellClass'] = ThumbnailCell
FilmStripColumn._defaults['cellClass'] = FilmStripCell