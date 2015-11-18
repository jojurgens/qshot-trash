

''' temp - jo is working on this

import os
paths = []
allNodes = nuke.allNodes()

def getQSavers(nodes):
    return [node for node in allNodes if 'Q_Saver' in node.Class()]

# Add paths from qSavers nodes
for node in getQSavers(nodes):
    paths.append(node.knob('file').getValue())

if not paths: # no qSavers found in scene; look for writeNodes
    writeNodes = [node for node in allNodes if node.Class() == 'Write']
    if writeNodes:
        for node in writeNodes:
            paths.append(node.knob('file').getValue())


print 'Output paths:',paths

moviePaths = []
for p in paths:
    if 'knerten' not in p:
        continue
    else:
        name = os.path.basename(p).split('#')[0][:-1]
        print name
        movie = 'N:/knerten_03/edit/footage/6_comp/%s.mov' % name
        moviePaths.append((p, movie))
print 'Movie output', moviePaths

if moviePath:


nuke.root().knob('first_frame').getValue()
nuke.root().knob('last_frame').getValue()
nuke.root().knob('fps').getValue()

'''






'''
expectPath = r'\project\seq\shot\output_comp\kula.mov'
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula.##.jpg')   == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula_##.jpg')   == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula.#.jpg')    == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula_#.jpg')    == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula##.jpg')    == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula.%04d.jpg') == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula_%04d.jpg') == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula.%03d.jpg') == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula_%06d.jpg') == r'\\qfile01\pipeline' + expectPath
assert getMoviePath('S:/project/seq/shot/output_comp/kula/kula%05d.jpg')  == r'\\qfile01\pipeline' + expectPath

assert getMoviePath('N:/project/seq/shot/output_comp/kula/kula.##.jpg')   == r'\\qfile01\feature' + expectPath
assert getMoviePath('n:/project/seq/shot/output_comp/kula/kula.##.jpg')   == r'\\qfile01\feature' + expectPath
assert getMoviePath('P:/project/seq/shot/output_comp/kula/kula.##.jpg')   == r'\\qfile01\production' + expectPath
assert getMoviePath('Q:/project/seq/shot/output_comp/kula/kula.##.jpg')   == r'\\qfile01\series' + expectPath
assert getMoviePath(r'\\qfile01\feature\project\seq\shot\output_comp\kula\kula.##.jpg')\
       == r'\\qfile01\feature' + expectPath
'''
