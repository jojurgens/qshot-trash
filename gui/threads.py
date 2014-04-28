import os, time
from copy import deepcopy
from qshot.qt import QtCore, QtGui
import qshot.config as CONFIG
import qshot.loggers
from qshot.lib.qpath import Path

import qshot.projectpaths.projectpaths


##def thread_run(func):
##	def wrapper(*args):
##		tm = time.time()
##		res = func(*args)
##		return res
##	return wrapper
##
##def thread_start(func):
##	def wrapper(thread_manager, *args, **kwargs):
##		tm = time.time()
##
##		name, thread = func(thread_manager, *args, **kwargs)
##
##		config = getattr(thread_manager, name)
##
##		if config['run_once'] and (config['running'] or config['finished']):
##			return
##
##		# bug: The finished signal (qt default) supposedly shouold be called when
##		# thread is finished, but it's triggered the moment we connect to it
##		thread._thread_finished_private.connect(
##		    lambda tm=tm, t=thread, n=name:
##		    thread_manager.on_finished_for_real(t, n, tm))
##
##		#thread.done.connect(lambda tm=tm, n=name: obj.__on_done(n, tm))
##		#thread.destroyed.connect(lambda tm=tm, n=name: obj.__on_destroyed(n, tm))
##		thread_manager.running_threads[id(thread)] = thread
##
##		thread_manager.thread_started.emit()
##		thread.start()
##		#thread.started = True
##		#thread.suppekuk = True
##
##
##		config.update({
##		    #'thread': thread,
##		    'started': True,
##		    'running': True,
##		    'finished': False
##		})
##		config['threads'][id(thread)] = thread
##
##
##		return thread
##
##	return wrapper


class ThreadManager(QtCore.QObject):
	__logname = 'qshot.threads.ThreadManager'
	__debug   = qshot.loggers.register_logger(__logname).debug
	__signal  = qshot.loggers.register_logger(__logname+'.signals').warn
	__critical= qshot.loggers.register_logger(__logname).critical

	thread_started = QtCore.pyqtSignal()
	thread_stopped = QtCore.pyqtSignal()

	def __init__(self, parent, classes=None, _oWnEr_=None, beta=None):
		super(ThreadManager, self).__init__(parent)
		self.__debug('')
		self.parent = parent
		self.beta = beta
		self._oWnEr_ = _oWnEr_
		self.running_threads = {}

	def run_thread(self, class_, **kwargs):
		tm = time.time()

		#name, thread = func(thread_manager, *args, **kwargs)

		#config = getattr(thread_manager, name)

		#if config['run_once'] and (config['running'] or config['finished']):
		#	return

		# bug: The finished signal (qt default) supposedly shouold be called when
		# thread is finished, but it's triggered the moment we connect to it
		thread = class_(**kwargs)

		thread._thread_finished_private.connect(
		    lambda tm=tm, t=thread: self.on_finished_for_real(t, tm))

		#thread.done.connect(lambda tm=tm, n=name: obj.__on_done(n, tm))
		#thread.destroyed.connect(lambda tm=tm, n=name: obj.__on_destroyed(n, tm))
		self.running_threads[id(thread)] = thread

		self.thread_started.emit()
		thread.start()
		#thread.started = True
		#thread.suppekuk = True


##		config.update({
##		    #'thread': thread,
##		    'started': True,
##		    'running': True,
##		    'finished': False
##		})
##		config['threads'][id(thread)] = thread


		return thread

	#return wrapper


	def stop_thread(self, name='', id=None):
		'''Stop any running thread matching given id or name. We do this by setting
		DIE on the thread object to True. This is picked up by the running thread
		once it has finished a loop. Once DIE has been set to True, the thread will
		finish whatever it's doing, but it will not emit its final result. etc),
		but it .'''
		self.__debug('STOP THREAD: '+name)
		#config = getattr(self, name, None)

		if id and id in self.running_threads:
			# stop specific thread
			self.running_threads[id].DIE = True
			#config['threads'][thread_id] = None
		elif name:
			# stop all thread instances
			running_threads = [t for t in self.running_threads.values() \
			                   if t.__name__==name]
			for thread in running_threads:
				# set thread.DIE. This will make the thread kill itself as
				# soon as it's able to (ie when finishing a loop iteration)
				thread.DIE = True

##					# remove reference to thread
##					# shouold test and debug this a bit more - is it really really killed?
##					config['threads'][thread_id] = None

##	#@thread_start
##	def run_guess_imseqs(self, projectname, seqname, step, shotlist):
##		self.__debug('')
##		#self.SHOTLIST = shotlist
####		for shot in self.SHOTLIST.shots:
####			# temp shotgun hack, image_sequence not set
####			try:
####				if not shot.image_sequence:
####					shot['image_sequence'] = '...'
####					shot['image_sequence_info'] = CONFIG.imseq_info_default.copy()
####					shot['image_sequence_info']['loading'] = True
####			except:
####				shot['image_sequence'] = '...'
####				shot['image_sequence_info'] = CONFIG.imseq_info_default.copy()
####				shot['image_sequence_info']['loading'] = True
####
####		# deepcopy data to avoid any shared references
####		# NO NO NO NO you fucker, too heavy. onkly use what we need
##		#shots = shotlist.extract(deepcopy=True)
##
##		if CONFIG.reload_scripts: reload(projectpaths)
##
##		# ----------------------------------------------------------------------
##
##		thread = ImseqThread(parent=self.parent,
##		              projectname = projectname,
##		              seqname = seqname,
##		              step = str(step),
##		              local = False,
##		              shots = shotdata,
##		              filepaths=projectpaths.GetImageSequence(projectname)
##		              )
##
##		return 'guess_imseqs', thread


	def on_finished_for_real(self, thread, timed):
		self.__signal('ThreadManager.on_finished_for_real - thread finished: %s'\
		              % thread.__class__.__name__)
		if not thread.suppekuk:
			# way too soon
			return
##		config = getattr(self, name)
##
##		config.update({
##		    #'thread': None, # delete your bloody references!
##		    'running': False,
##		    'finished': True
##		})
##		config['runs'].append(timed)

		#for thread_id, thread in config['threads'].items():
		del(self.running_threads[id(thread)])

		self.thread_stopped.emit()


	def __on_destroyed(self, name, timed):
		self.__signal('__on_destroyed (%s)' % name)


class _ThreadBase(QtCore.QThread):
	# do not connect to this signal. Use TheadManager.thread_stopped or self.thread_stopped
	_thread_finished_private = QtCore.pyqtSignal()
	thread_finished_YEAH = QtCore.pyqtSignal(object)

	def __init__(self, parent):
		super(_ThreadBase, self).__init__(parent)
		self.DIE = False
		#self.started = False
		self.suppekuk = False

	def emit_finished(self, bah=None):
		self.suppekuk = True
		#self.started = 39393
		self._thread_finished_private.emit()
		self.thread_finished_YEAH.emit(bah)

	def start(self):
		self.time_started = time.time()
		super(_ThreadBase, self).start()


class ImseqThread(_ThreadBase):
	#__name__ = 'ImseqThread'
	thread_found_imseq = QtCore.pyqtSignal(str, object)
	thread_finished_YEAH = QtCore.pyqtSignal(object)

	__logname = 'qshot.threads.ImseqThread'
	__debug = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).critical
	__signal  = qshot.loggers.register_logger(__logname+'.signals').warn


	def __init__(self, parent, projectname, step, shotdata, projectpaths=None):
		super(ImseqThread, self).__init__(parent)
		self.__debug('')
		self.step = step
		self.shotdata = shotdata

		self.description = 'ImseqThread (%i shots)' % len(shotdata)

		print 'reload(qshot.projectpaths.projectpaths)'
		reload(qshot.projectpaths.projectpaths)

		self.projectpaths = projectpaths or \
		    qshot.projectpaths.projectpaths.GetImageSequence(projectname)

		from qshot.sql.model import Version
		#import time
		tm = time.time()
		db_versions = Version.find(
		    shots = [s['_sql'] for s in self.shotdata],
		    step = self.step)
		# this needs much improving
		self.db_versions = dict((v.code, v) for v in db_versions)
		print 'VERSION QUERY', time.time()-tm


	def find_db_versions(self):
		from qshot.sql.model import Version
		db_versions = Version.find(
		    shotdata = [s.data['_sql'] for s in self.shotdata],
		    step = self.step
		)

	#@thread_run
	def run(self):
		'''TODO: Merge with scan etc'''
		#import qshot.projectpaths.find_versions as find_versions
		#reload(find_versions)
		from qshot.sql.model import Version
		self.time_started = time.time()

		versions = []

		self.__debug('')
		import qshot.projectpaths.projectpaths_scratch as pp_scratch
		reload(pp_scratch)

		for i, shot in enumerate(self.shotdata):
			shot = shot['_sql']
			version = pp_scratch.find_latest_version(
			                                shot, self.step, self.projectpaths)
			versions.append(version)

			if qshot.loggers.annoying_logging[self.__logname]:
				self.__signal('thread %i: emit found_imseq for %s: %s'\
				              % (id(self), shot['name'], version))

			self.thread_found_imseq.emit(shot.code, version) # todo: emit id/obj


		import qshot.projectpaths.projectpaths_scratch as scratch
		reload(scratch)
		scratch.do_version_thing(self.db_versions, versions)

		self.emit_finished()






class QubeQueryThread(_ThreadBase):
	data_loaded = QtCore.pyqtSignal(dict)
	__debug = qshot.loggers.register_logger('qshot.threads.QubeQueryThread').debug
	__signal  = qshot.loggers.register_logger('qshot.threads.QubeQueryThread.signals').warn

	def __init__(self, parent, seqname):
		super(QubeQueryThread, self).__init__(parent)
		self.__debug('')
		self.seqname = seqname

	def run(self):
		self.__debug('')
		import qshot.gui.datatypes.qube_render as qube
		jobs = qube.pelle_render_info(self.seqname)
		self.__signal('emit data_loaded - %s jobs' % len(jobs))
		self.data_loaded.emit(jobs)