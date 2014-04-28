import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_page
import qshot.gui.thumbnail.thumbnail as thumbnail
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)




class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Assetfile'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': assetfile_menu.ViewContextMenu,
	        'GridContextMenuX_module': assetfile_menu
	    },
	    'config': {
		        'auto_load': False,
		        'has_sidebar': False,
		        'has_details': False,
		        'has_subtabs': False
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical

	def __init__(self, *args, **kwargs):
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		self.current_entities = []
		super(Page, self).__init__(*args, **kwargs)
		self.imageViewer = None
		self.step = None

	def load(self, entities, clear=True, force=False, inject=None,
		     maintain_selection=True, _caller='Assetfile-page', step=''):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))

		# Current entities are whichever entities were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.
		if entities[0]['entity_type']=='Task':
			self.step = entities[0]['step']
			self.current_entities = []
			step = []
			for e in entities:
				id_key = e['link_type'].lower()+'_id'
				self.current_entities.append(
				    {'entity_type': e['link_type'],
				     'project_id': e['project_id'],
				     'projectname': e['projectname'],
				     'id': e[id_key]})

##			steps = list(set([e['step'] for e in entities]))
##			if len(steps)==1:
##				self.toolBar.filter_type.blockSignals()

		else:
			self.step = ''
			self.current_entities = entities

		conditions = self.build_query(self.current_entities)

		self.GRID.load(conditions,
		               clear=clear,
		               force=force,
		               inject=inject,
		               _caller=_caller)
		self.widget.setCursor(Qt.ArrowCursor)

		if entities:
			self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['projectname']




	def build_query(self, assets):
##			entity_type = assets[0]['link_type']
##			ids = [e['asset_id'] for e in assets]
##		else:
		filters = self.get_filters()
		entity_type = assets[0]['entity_type']
		ids = [e['id'] for e in assets]

		conditions =  [
	        ['link_type', 'is', [entity_type]],
	        [entity_type.lower()+'_id', 'is', ids]]

		if filters.get('type'):
			if filters['type']==[u'(none)']:
				conditions.append(['type', 'is', None])
			else:
				conditions.append(['type', 'is', filters['type']])
		if filters.get('approved_only'):
			conditions.append(['status', 'is', ['apr']])

		self.__debug(str(conditions))

		conditions = {
	        'conditions': {
	            'operator': 'and',
	            'conditions': conditions
	            }
	        }
		return conditions


	def	_set_toolbar(self):
		self.__debug('')
		toolbar = super(Page, self)._set_toolbar()
		toolbar.signal_assetfile_filters_changed.connect(
		    lambda: self.load(self.current_entities,
		                      _caller='toolbar.signal_assetfile_filters_changed'))
		return toolbar


	def get_filters(self):
		type = qth.getValue(self.toolBar.filter_type)
		if type:
			type = type.split(' ')
		return {
		    'type': type,
		    'approved_only': qth.getValue(self.toolBar.filter_approved_checkbox)
		}


	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		if not self.current_entities or len(self.current_entities) != 1:
			message =  ['No asset','Multiple assets'][len(self.ENTITY_LIST2)>1] + ' selected.\n'
			message += 'Select a single asset before adding files'
			self.show_error(message, 'Nope, can\'t do, sorry')
			return
		try:
			self.__signal(unicode(dropped))
		except:
			self.__signal('')
		# todo: receive cell or index?
		reload(qshot.gui.thumbnail.thumbnail)
		added, exists = thumbnail.ASSETFILE_DROP(self, self.current_entities[0],
		                                         dropped, type=self.step.capitalize())

		if self.step:
			# when loaded from TaskPage, we automatically set step (NO, type for now)
			# to parent task's step. We add the curent step to AssetFileTypes so that
			# it'll show up in filter combo and contectmenu
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    self.current_entities[0]['projectname'], self.step.capitalize())

		self.load(self.current_entities, force=True, clear=False)


	def show_info_popup(self, lines, timeout=4000):
		from qshot.qt.gpl.message import PopupMessageWidget
		if not getattr(self, 'popup', None):
			self.popup = PopupMessageWidget(self.widget)
		self.popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.widget.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 40))
		return self.popup

	def hide_info_popup(self):
		if getattr(self, 'popup', None):
			self.popup.hide()


	def on_double_clicked(self, view, index):
		# todo: receive cell or index?
		self.__signal('%i/%i' % (index.row(),index.column()))
		import qshot.entities.note.note_edit_scratch as note_scratch
		reload(note_scratch)
		note_scratch.ASSETFILE_onClicked(self, self.widget, view, index)

if __name__=='__main__':
	from qshot import Path
	from qshot.sql.model import Assetfile
	#files = Assetfile.find(Assetfile.path.like('%/design/%'))

	files = Assetfile.find(Assetfile.type=='design')
	for f in files:
		splat = f.path.split('esign/')[-1]
		#prinxt 'design/'+splat
		f.code = f.type+'/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()


	files = Assetfile.find(Assetfile.type=='reference')
	for f in files:
		splat = f.path.split('reference/')[-1].split('/ref/')[-1].split('/Ref/')[-1].split('/design/')[-1]
		#prinxt 'reference/'+splat
		f.code = 'reference/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()

	files = Assetfile.find(Assetfile.path.like('%/dailies/%'))
	for f in files:
		splat = f.path.split('dailies/')[-1]
		#prinxt 'design/'+splat
		f.code = 'dailies/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()