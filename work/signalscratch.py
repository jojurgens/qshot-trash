
		# Set up signals that are emitted by all views, then caught and emitted
		# once by the controller
##		for view in self.viewManager.views():
##			if qshotConfig.EMIT_DATA:
##				view.signal_selectionChanged.connect(         lambda slction: self.emitSignal('0221 selectionChanged',         self.signal_selectionChanged, view, slction))
##				view.signal_afterSelectionChanged.connect(        lambda slction: self.emitSignal('0223 selectionChanged',         self.signal_selectionChanged, view, slction))
##
####			view.signal_selectionChanged_INDEXES.connect(      lambda slction: self.emitSignal('0222 selectionChanged_INDEXES', self.signal_selectionChanged_INDEXES, view, slction))
####			view.signal_afterSelectionChanged_INDEXES.connect( lambda slction: self.emitSignal('0224 afterSelectionChanged_INDEXES', self.signal_afterSelectionChanged_INDEXES, view, slction))
##
##			view.signal_selectionChanged_INDEXES.connect(      lambda slction: self.signal_selectionChanged_INDEXES.emit(view, slction))
##			view.signal_afterSelectionChanged_INDEXES.connect( lambda slction: self.signal_afterSelectionChanged_INDEXES.emit(view, slction))







MainPages


		"""

##		def received_signal_view_selection_changed(*x):
##			print 'received signal_pages_view_selection_changed'
##			self.signal_pages_view_selection_changed.emit(*x)
##			print 'emitted signal_pages_view_selection_changed'
		w = page.widget
		emit = self.emit_signal
##		w.signal_view_selection_changed.connect(received_signal_view_selection_changed)


		def emit_signal(name, signal, *args):
			signal.emit(*args)
##
##		w.signal_view_selection_changed.connect(
##		    lambda *x: emit_signal('selection_changed',
##		                           self.signal_pages_view_selection_changed, *x))

		w.signal_view_selection_changed_INDEXES.connect(
		    lambda *x: emit_signal('selection_changed_INDEXES',
		                           self.signal_pages_view_selection_changed_INDEXES, *x))
##
##		w.signal_after_view_selection_changed.connect(
##		    lambda *x: emit_signal('selection_changed',
##		                           self.signal_pages_after_view_selection_changed, *x))
##
		w.signal_after_view_selection_changed_INDEXES.connect(
		    lambda *x: emit_signal('selection_changed_INDEXES',
		                           self.signal_pages_after_view_selection_changed_INDEXES, *x))
##
##		w.signal_data_loaded.connect(
##		    lambda *x: emit_signal('data_loaded',
##		                           self.signal_data_loaded, *x))
##
##		w.signal_view_doubleclicked.connect(
##		    lambda *x: emit_signal('view_doubleclicked',
##		                           self.signal_view_doubleclicked, *x))


		#w.signal_view_selection_changed_INDEXES.connect(      lambda *x: self.signal_pages_view_selection_changed.emit(*x))
##		w.signal_after_view_selection_changed.connect(        lambda *x: emit(self.signal_after_view_selection_changed, *x))
##		w.signal_after_view_selection_changed_INDEXES.connect(lambda *x: emit(self.signal_after_view_selection_changed_INDEXES, *x))
##		w.signal_data_loaded.connect(                         lambda *x: emit(self.signal_data_loaded, *x))
##		w.signal_view_doubleclicked.connect(                  lambda *x: emit(self.signal_view_doubleclicked, *x))

##		page.widget.signal_view_selection_changed.connect(
##	        lambda *x: self.emit_signal(self.signal_view_selection_changed, *x))

##		page.widget.signal_data_loaded.connect(
##		    lambda x: self.signal_data_loaded.emit(x))


		"""