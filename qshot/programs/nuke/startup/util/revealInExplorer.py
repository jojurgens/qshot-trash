import os
import nuke

def revealInExplorer():
  node = nuke.selectedNode()
  if not node:
    nuke.message('Nothing selected')
    return
  filename = nuke.filename(node)
  if not filename:
    filename = node['file'].value()
  if not filename:
    nuke.message('No file path set on node')

  dirname = os.path.dirname(filename)

  os.startfile(dirname)