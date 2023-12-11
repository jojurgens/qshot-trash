from __future__ import print_function
from qshot import sdict

class HackaDoodle(sdict):
	pass

class current_bundle(object):
	def import_module(self, name):
		# yes, yes, should use imp. but dont remember how it works
		if name=='views':
			from qshot.qt.tank.tk_framework_qtwidgets import view as views
			return views
		#if name=='shotgun_search_widget':
		#	import shotgun_search_widget
		#	return shotgun_search_widget
		#if name=='global_search_widget':
		#	import global_search_widget
		#	return global_search_widget
		if name=='elided_label':
			from qshot.qt.tank.tk_framework_qtwidgets import elided_label
			return elided_label
		#if name=='search_completer':
		#	import search_completer
		#	return search_completer

	def log_debug(self, text):
		print(text)

	style_constants = {
	    'SG_HIGHLIGHT_COLOR': 'pink'
	}

	context = HackaDoodle(project = {'id':1})

	class _SGTK:
		class ShotGun:
			server_caps = HackaDoodle(version=666, )
		shotgun = ShotGun()

	sgtk = _SGTK()

class ShotgunHackClass(object):
	def __init__(self, *args, **kwargs):
		pass

	def field_is_editable(self): # shotgun_globals
		return True

	def safe_delete_later(self, widget): # utils
		widget.deleteLater() # PySide 2 bah

	def get_valid_types(self, entity_type, field_name):
		return ['Asset', 'Shot']

	def get_sanitized_data(self, *x, **xx):
		pass

	def ShotgunDataRetriever(self, *args, **kwargs):
		class FakeSignal:
			def connect(self, slot):
				pass

		class ShotgunDataRetriever(object):
			work_completed = FakeSignal()
			work_failure = FakeSignal()
			def __init__(self, *args, **kwargs):
				pass
			def start(self):
				pass
			def clear(self):
				pass
			def execute_text_search(self, text, entity_search_criteria, project_ids):
				self

		return ShotgunDataRetriever(*args, **kwargs)


SHOTGUN_HACK = ShotgunHackClass()

##class ShotgunDataRetriever(object):
##	def __init__(self, *args, **kwargs):
##		pass

def import_framework(framework, name):
	return SHOTGUN_HACK
##	if name == 'shotgun_globals':
##		return SHOTGUN_HACK
##	elif name=='shotgun_data':
##		return SHOTGUN_DATA
##	elif name=='utils':
##		return UTILS
##	else:
##		raise Exception('fuck you')

##class shotgun_globals:
##	def field_is_editable(self):
##		return True
##
##class utils:
##	def safe_delete_later(self, widget):
##		widget.deleteLater() # PySide 2 bah

##SHOTGUN_GLOBALS = shotgun_globals()
##UTILS = utils()