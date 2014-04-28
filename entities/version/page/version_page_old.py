from qshot.qt import QtCore
import qshot.lib.qpath.pathstr as pathstr
import qshot.lib.helpers as h
import qshot.gui.pages.entity_page
import qshot.loggers as loggers
import qshot.entities.version.page.version_columns as version_columns
import qshot.entities.version.page.version_toolbar as version_toolbar

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
_debug = loggers.register_logger(_LOGNAME).debug


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Version'

	load_media_from_versionpage = QtCore.pyqtSignal(list)

	__debug = loggers.register_logger(_LOGNAME +'.Page').debug
	__signal = loggers.register_logger(_LOGNAME +'.Page.signals').warn
	__critical = loggers.register_logger(_LOGNAME +'.Page').critical

	_column_config = version_columns.ColumnConfig()

	def __init__(self, *args, **kwargs):
		self.__critical('')
		super(Page, self).__init__(*args, **kwargs)


	def _set_toolbar(self, width=None, height=None):
		self.__debug('')
		tb = version_toolbar.ToolBar(self.widget, self,
		                             height = 25,
		                             ENTITY_TYPE = self.page_type,
		                             PROJECTNAME = self.projectname,
		                             STEPS = None,
		                             APP_ID = self._app_id,
		                             DADDY = self,
		                             view_controller = self.CONTROLLER) # todo: self.classes
		return tb

	def load(self, data, _caller=''):
		if not data:
			self.__critical('no data; abort')
			self.clear()
			return
		self.__critical('%i data entries'%len(data))

		versions, shot = None, None
		if data[0]['entity_type'] == 'Shot': # temp hackarooni when this  is called whens selcting shot row
			versions = []
			for shot in data:
				if shot['versions']=='deferred_load':
					continue
				versions.extend(shot['versions'])
				#version['_SHOT'] = shot
##				for version in shot['versions']:
##					version.__SHOTNAME__X__ = shot['code']
##	##				sourcedata.append(v)
##	#			versions.extend(d['versions'])
			data = versions
			del(versions, shot)

		versiondata = [extract_version_data(d) for d in data]

		self.CONTROLLER.updateView(versiondata, emit_layout_changed = True)

	def _on_selection_c!hanged(self, rows):
		self.__signal('')
		versions = [r.sourcedata for r in rows]
		self.widget.load_media_from_versionpage.emit(versions)

		#import qshot.gui.pages.version.version_scratch as scratch
		#scratch.media_load(self, version_ids)

def CODE(v):
	code = v['code'].split(v['step'])[-1].replace('-fullres','')
	return code

def ERRORS(version):
	if not version or not version['_errors']:
		return ''
	err = []
	for line in version['_errors'].split(';;'):
		if line.startswith('#1'):
			err.append('<font color=red>%s</font>'%line[3:])
		elif line.startswith('#2'):
			err.append('<font color=yellow>%s</font>'%line[3:])
		else:
			err.append(line[3:])
	return '<br>'.join(err)


def extract_version_data(v):
	_debug(str(v))
	# todo: this belongs somewhere else
	versiondata = []
	#for i, v in enumerate(data):
	#	v = data[0]

	# dont do this - requres a query if media not fetched:
##	fullres = [m for m in v['media'] if m.type=='fullres']
##	proxy   = [m for m in v['media'] if m.type=='proxy']
##
##	# use fullres or proxy for file display
##	# todo: pass which? what iof only one exists?
##	if fullres:
##		files = fullres[0]
##	elif proxy:
##		files = proxy[0]
##	else:
##		files = []

	size = pathstr.size_pretty('', v['size'])
	code = CODE(v)

	def table_row(k, v):
		return '<tr><td><b><font color="#808080">%s:</font></b></td><td><font color=#C0C0C0>%s</font></td></tr>' % (k, v)

	size = pathstr.size_pretty('', v['size'])
	summary_frames = [
	        table_row('Size',       size),
	        table_row('Length',     v['length']),
	        table_row('Missing',    v['missing_frameranges'] or 0),
	        #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	        #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	]
	summary_frames = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	        table_row('Age', h.time_ago(v['newest']).replace(' ago','')),
	        table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y')),
	        table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y')),

##	        table_row('Oldest frame', '%s (%s)'\
##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
##	        table_row('Newest frame', '%s (%s)'\
##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	        #table_row('Days',  v.days),
	        table_row('Range', '%s days' % v['age_difference']),
	        ]
	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)

	versiondata = {
            'id': v['id'],
	        'code': v['code'],
	        'name': v['name'],
	        'summary_frames': summary_frames,
	        'summary_dates': summary_dates,
	        'shotname': getattr(v, '__SHOTNAME__X__', -1),
	        'status': '',
	        'errors': ERRORS(v),
	        'length': v['length'],
            'date': v['newest'],
            'missing_frameranges': v['missing_frameranges'],
            'path': v['path_full'],
	        'size': size,
		    'hello': 'skjedw39'
    }
	return versiondata


if __name__=='__main__':
	Page().show()