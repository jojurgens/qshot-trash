def find_menu_items(menu, _path = None):
    """Extracts items from a given Nuke menu

    Returns a list of strings, with the path to each item

    Ignores divider lines and hidden items (ones like "@;&CopyBranch" for shift+k)

    >>> found = find_menu_items(nuke.menu("Nodes"))
    >>> found.sort()
    >>> found[:5]
    ['3D/Axis', '3D/Camera', '3D/CameraTracker', '3D/DepthGenerator', '3D/Geometry/Card']
    """
    import nuke

    found = []

    mi = menu.items()
    for i in mi:
        if isinstance(i, nuke.Menu):
            # Sub-menu, recurse
            mname = i.name().replace("&", "")
            subpath = "/".join(x for x in (_path, mname) if x is not None)
            sub_found = find_menu_items(menu = i, _path = subpath)
            found.extend(sub_found)
        elif isinstance(i, nuke.MenuItem):
            if i.name() == "":
                # Skip dividers
                continue
            if i.name().startswith("@;"):
                # Skip hidden items
                continue

            subpath = "/".join(x for x in (_path, i.name()) if x is not None)
            found.append(subpath)

    return found




class NodeWeights(object):
    def __init__(self, fname = None):
        self.fname = fname
        self._weights = {}

    def load(self):
        if self.fname is None:
            return

        def _load_internal():
            import json
            if not os.path.isfile(self.fname):
                print "Weight file does not exist"
                return
            f = open(self.fname)
            self._weights = json.load(f)
            f.close()

        # Catch any errors, print traceback and continue
        try:
            _load_internal()
        except Exception:
            print "Error loading node weights"
            import traceback
            traceback.print_exc()

    def save(self):
        if self.fname is None:
            print "Not saving node weights, no file specified"
            return

        def _save_internal():
            import json
            ndir = os.path.dirname(self.fname)
            if not os.path.isdir(ndir):
                try:
                    os.mkdir(ndir)
                except OSError, e:
                    if e.errno != 17: # errno 17 is "already exists"
                        raise

            f = open(self.fname, "w")
            # TODO: Limit number of saved items to some sane number
            json.dump(self._weights, fp = f)
            f.close()

        # Catch any errors, print traceback and continue
        try:
            _save_internal()
        except Exception:
            print "Error saving node weights"
            import traceback
            traceback.print_exc()

    def get(self, k, default = 0):
        if len(self._weights.values()) == 0:
            maxval = 1.0
        else:
            maxval = max(self._weights.values())
            maxval = max(1, maxval)
            maxval = float(maxval)

        return self._weights.get(k, default) / maxval

    def increment(self, key):
        self._weights.setdefault(key, 0)
        self._weights[key] += 1



class Model():

	def data(self, index, role = Qt.DisplayRole):

		if role == Qt.DecorationRole:
			weight = self._items[index.row()]['score']

			hue = 0.4
			if not QSHOT:
				sat = weight
			else:
				sat = 0.4

			if index.row() % 2 == 0:
				col = QtGui.QColor.fromHsvF(hue, sat, 0.9)
			else:
				col = QtGui.QColor.fromHsvF(hue, sat, 0.8)

			pix = QtGui.QPixmap(6, 12)
			pix.fill(col)
			return pix

class CompleterWidget(QtGui.QWidget):



##		# Node weighting
##		#self.weights = NodeWeights(os.path.expanduser("~/.nuke/tabtabtab_weights.json"))
##		# jj
##		if not nodes:
##			if not QSHOT:
##				self.weights = NodeWeights("C:/qvisten_pipeline/qshot/tabtabtab_weights.json")
##				self.weights.load() # weights.save() called in close method
##			else:
##				self.weights = {}
##
##				try:
##					import nuke
##					nodes = find_menu_items(nuke.menu("Nodes"))
##				except ImportError:
##					# FIXME: For testing outside Nuke, should be refactored
##					from qshot.qt.widgets.data_test import menu_items
##					nodes = menu_items





##		class ShitBang(QtGui.QDialog):
##			def __init__(self, parent, things):
##				super(ShitBang, self).__init__(parent)
##				layout = QtGui.QVBoxLayout()
##				layout.addWidget(things)
##				layout.setContentsMargins(0, 0, 0, 0)
##				self.setLayout(layout)
##				self.setWindowFlags(Qt.FramelessWindowHint)
##				self.resize(200, 300)
##
##		import qshot.qt.qthelpers as qth
##		daddy = qth.findTopParent(parent)
##		listwidgetdialog = ShitBang(daddy, self.things)
##		listwidgetdialog.show()

##	def under_cursor(self):
##		return
##		def clamp(val, mi, ma):
##			return max(min(val, ma), mi)
##
##		# Get cursor position, and screen dimensions on active screen
##		cursor = QtGui.QCursor().pos()
##		screen = QtGui.QDesktopWidget().screenGeometry(cursor)
##
##		# Get window position so cursor is just over text input
##		xpos = cursor.x() - (self.width()/2)
##		ypos = cursor.y() - 13
##
##		# Clamp window location to prevent it going offscreen
##		xpos = clamp(xpos, screen.left(), screen.right() - self.width())
##		ypos = clamp(ypos, screen.top(), screen.bottom() - (self.height()-13))
##
##		# Move window
##		self.move(xpos, ypos)





##_tabtabtab_instance = None
##def main():
##	global _tabtabtab_instance
##
##	if _tabtabtab_instance is not None:
##		# TODO: Is there a better way of doing this? If a
##		# CompleterWidget is instanced, it goes out of scope at end of
##		# function and disappers instantly. This seems like a
##		# reasonable "workaround"
##
##		_tabtabtab_instance.under_cursor()
##		_tabtabtab_instance.show()
##		_tabtabtab_instance.raise_()
##		return
##
##	def on_create(menupath):
##		try:
##			import nuke
##			m = nuke.menu("Nodes")
##			mitem = m.findItem(menupath)
##			mitem.invoke()
##		except ImportError:
##			prinxt "creating %s" % menupath
##
##	t = CompleterWidget(on_create = on_create, winflags = Qt.FramelessWindowHint)
##
##	# Make dialog appear under cursor, as Nuke's builtin one does
##	t.under_cursor()
##
##	# Show, and make front-most window (mostly for OS X)
##	t.show()
##	t.raise_()
##
##	# Keep the CompleterWidget alive, but don't keep an extra
##	# reference to it, otherwise Nuke segfaults on exit. Hacky.
##	# https://github.com/dbr/tabtabtab-nuke/issues/4
##	import weakref
##	_tabtabtab_instance = weakref.proxy(t)
##
##
##if __name__ == '__main__':
##	try:
##		import nuke
##		m_edit = nuke.menu("Nuke").findItem("Edit")
##		m_edit.addCommand("Tabtabtab", main, "Tab")
##	except ImportError:
##		# For testing outside Nuke
##		qapp = QtGui.QApplication(sys.argv)
##		main()
##		qapp.exec_()