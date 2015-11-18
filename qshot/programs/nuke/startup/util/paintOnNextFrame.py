import nuke
strokes = []

def getStrokes(layer):
	for element in layer:
		if isinstance(element, nuke.rotopaint.Layer):
			getStrokes(element)
		elif isinstance(element, nuke.rotopaint.Stroke) \
		     or isinstance(element, nuke.rotopaint.Shape):
			strokes.append(element)
	return strokes

def paintOnNextFrame(direction):
	nodes = nuke.selectedNodes('RotoPaint')
	nodes.extend(nuke.selectedNodes('Roto'))
	for n in nodes:
		nodec = n['curves']
		nlayer = nodec.rootLayer
		getStrokes(nlayer)

		for i in strokes:
			attribs = i.getAttributes()
			f = nuke.frame()
			if int(attribs.getValue(0,'ltt')) == 2 \
			   and int(attribs.getValue(0,'ltn'))==nuke.frame():
				attribs.remove('ltt')
				attribs.add('ltt', 4)
				attribs.remove('ltm')
				if direction > 0:
					attribs.add('ltm', f+direction)
				else:
					attribs.remove('ltn')
					attribs.add('ltn', f+direction)
					attribs.add('ltm', f)
		nodec.changed()