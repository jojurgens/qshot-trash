import os, sys

def startup():
	dirname = os.path.dirname
	qshot_dir = dirname(dirname(__file__))
	qscripts_dir = dirname(dirname(dirname(qshot_dir)))

	for i, p in enumerate(sys.path):
		if 'qshot' in p:
			sys.path.pop(i)

	sys.path.append(qshot_dir)

	for i, p in enumerate(sys.path):
		if os.path.basename(p) == 'qscripts'  and p != qscripts_dir:
			sys.path[i] = qscripts_dir
			break
	if not any([(os.path.basename(x) == 'qscripts') for x in sys.path]):
		sys.path.append(qscripts_dir)

if __name__=='__main__':
	startup()