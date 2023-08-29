import sys
try:
	from Deadline.DeadlinesConnect import DeadlineCon
except:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon