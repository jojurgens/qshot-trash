import sys
try:
	from Deadline.DeadlinesConnect import DeadlineCon
except:
	sys.path.append(r'\\storage.qvissten.no\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon