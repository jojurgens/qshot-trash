from __future__ import print_function
import os, sys
if sys.version_info[0] < 3:
	raise Exception("Must be using Python 3")

root = r'C:\qvisten_pipeline\qshotclean'
COUNT = 0

def striplines(pyfile, write_to=''):
	global COUNT
	lines = []
	with open(pyfile, 'r', newline='') as f:
		for line in f.readlines():
			if not line.strip().startswith('##'):
				lines.append(line)
			else:
				COUNT += 1

	with open(pyfile, 'w', newline='') as f:
		f.write(''.join(lines))

if __name__=='__main__':
	for root, dirs, files in os.walk(root):
		for filename in files:
			if filename.endswith('.py'):
				try:
					striplines(root + '/' + filename)
				except Exception as err:
					print('FUCKING FAILURE:', (root + '/' + filename))
					print(err)

	print(COUNT)

##def striplines(f, write_to=''):
##	lines = []
##	f = Path(f)
##	if 1:
##		for line in f.lines():
##			if line.strip().startswith('#') and 'utf-8' not in line:
##				if '"""' not in line and "'''" not in line:
##					lines.append('#')
##				else:
##					lines.append(line)
##			elif not line.startswith('#') and len(line)>3 \
##			     and ((line.startswith('"""') and line.endswith('"""'))\
##			          or (line.startswith("'''") and line.endswith("'''"))):
##				lines.append('""" """')
##			else:
##				lines.append(line)
##	#except Exception as f:
##	#	print 'FAIL', f
##	target = f.replace('qshot-dev', 'qshot-stripped')
##	Path(target).write('\n'.join(lines))