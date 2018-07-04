from qshot import Path, ROOT

def edit_in_photoshop(entity, widget=None):
	path = Path(entity['path'])
	if not path.exists():
		raise Exception('file not exists')
	copydir = Path(path.parent, 'photoshop').append_date(now=True)
	path = path.copy_to(copydir)
	copydir.startfile()

	import win32com.client
	psApp = win32com.client.Dispatch("Photoshop.Application")
	psApp.Open(str(path))
	doc = psApp.Application.ActiveDocument

	source = str(entity['id']) #database id of gallery item
	doc.Info.Source = str(entity['id'])

	#title = 'q001.0_s001.0'
	#doc.Info.Title = title

	#category = 'feature'
	#doc.Info.Category = category

	doc.Info.JobName = ROOT+'/apps/ps_edit/cmd.py'