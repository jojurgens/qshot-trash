import qshot.programs.maya.playblast as blast

def getVisibleModelPanels():
	return [panel for panel in p.mel.getVisiblePanels() \
	        if panel.startswith('modelPanel')]

def screenGrab(batch=False):
	import sys
	from PySide.QtGui import QPixmap, QApplication, QImage
	filename = p.sceneName().split('knutsen/')[-1].replace('/',';')
	print p.sceneName(), 'd:/'+filename+'.png'
	p.currentTime(p.currentTime(q=1))

	for panel in getVisibleModelPanels():
		p.mel.eval('modelEditor -e -%s 0 %s' % ('grid', panel))

	app = QApplication.instance()

	from qshot.qt.launch import getMayaWindow
	mayaWindow = getMayaWindow()

	windows = p.lsUI(wnd=True)
	for win in windows:
		if win.name() not in ('MayaWindow', 'MayaWindow|nexFloatWindow'):
			try:
				win.setVisible(False)
			except Exception as err:
				print err
		#blast.blastSetup(hud=False)
		#QPixmap.grabWindow(getMayaWindow().winId()).save('d:/'+filename, 'png')
		QPixmap.grabWindow(app.desktop().winId()).save('d:/'+filename+'.png', 'png')

		image = QImage('d:/'+filename+'.png')
		copy = image.copy(mayaWindow.pos().x(), mayaWindow.pos().y(), mayaWindow.width(), mayaWindow.height());
		copy.save('d:/'+filename+'.png')


	if not batch:
		for win in windows:
			if win.name() != 'MayaWindow':
				print 39838398, win.name()
				win.setVisible(True)


if __name__=='__main__':
	from qshot import Path
	i  = 0
	for f in Path('n:/knutsen/asset/char').walk(['*.ma','*.mb']):
		if i==0 or i==1 or i==2:
			i += 1
			continue

		if '.mb' in f or '.ma' in f:
			filename = f.split('knutsen/')[-1].replace('/',';')

			if not Path('d:/'+filename+'.png').exists():
			   	#and not Path('d:/x/'+filename).exists():
				print i,'screengrab', filename
				Path('d:/x/'+filename).write('')
				# file -f -options "v=0" -loadReferenceDepth "none"  -typ "mayaAscii" -o "N:/knutsen/asset/char/amanda/model/dev/amanda_model.ma";addRecentFile("N:/knutsen/asset/char/amanda/model/dev/amanda_model.ma", "mayaAscii");

				#p.mel.evalDeferred('file -f -o "%s"; python("screenGrab(1)");' % f)
				typ = ['mayaBinary', 'mayaAscii'][f.lower().endswith('.ma')]
				#print "p.mel.eval('file -f -options \"v=0\" -typ \"%s\" -o \"%s\"')" % (typ, f)
				try:
					p.mel.eval('file -f -options "v=0" -typ "%s" -o "%s"' % (typ, f))
				except:
					pass
				#p.mel.eval(('file -r -type "{typ}" -gl -loadReferenceDepth "all" -mergeNamespacesOnClash false -namespace "turnaround" '
				#		   '-options "v=0" "{f}";').format(**locals()))

				screenGrab(1)
		i += 1
##	windows = p.lsUI(wnd=True)
##	for win in windows:
##		if win.name() != 'MayaWindow':
##			print 'setVisible', win.name()
##			try:
##				win.setVisible(True)
##			except Exception as err:
##				print 'window error:', win.name(). err