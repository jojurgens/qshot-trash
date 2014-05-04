import time
import traceback
from qshot import Path
tm = time.time()
import pysvn
import qlib.helpers as h
client = pysvn.Client()
print 'pysvn', round(time.time()-tm, 5), 'seconds'

class SvnLog:
	def __init__(self):
		self._client = None
		self.log = []

	@property
	def client(self):
		if not self._client:
			import qsvn.svn as svn
			self._client = svn.Client()
		return self._client


	def read(self, path, limit=10):
		"""Get file's log, return dict keyed by revision number"""
		try:
			messages = self.client.client.log(path, limit=limit)
		except Exception as err:
			return []
		for entry in messages:
			fileLog = {}
			epochGm= time.gmtime(entry['date'])
			r=str(entry['revision'].number)
			fileLog['author']    = entry['author']
			fileLog['date']	    = entry['date']
			fileLog['dateLongString']= time.strftime('b %d, %Y %H:%M:%S',epochGm)
			fileLog['dateString']= time.strftime('%b %d, %Y - %H:%M',epochGm)
			fileLog['message']   = entry['message']
			fileLog['revision']=r
			self.log.append(fileLog)
		return self.log

	def prettyPrint(self):
		""" Writes nicely formatted log."""
		printLog = ''
		for f in self.log:
			#fileLog=log[f][r]
			printLog += f['author'].ljust(10)
			printLog += f['dateString'].ljust(24)
			printLog += f['message']
			printLog += '\n'
		return printLog

	def html(self):
		table = ['<table border=0 cellspacing=2 width=100%>']
		for f in self.log:
			table.append(('<tr><td align=right>{revision} </td>'
			              '<td> </td>'
			              '<td> </td>'
			              '<td> {author} </td>'
			              '<td> </td>'
			              '<td> </td>'
			              '<td> {dateString} </td>'
			              '<td> {message}</td></tr>').format(**f))
		table.append('</table>')
		return '\n'.join(table)


if __name__=='__main__':
	svnlog = SvnLog()
	tm = time.time()
	log = svnlog.read(r"N:\knutsen\asset\char\knutsen\model\dev\knutsen_model.ma", 50)
	print svnlog.prettyPrint()
	print time.time()-tm
	print