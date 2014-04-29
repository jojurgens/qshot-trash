from qshot import Path
FILE = Path(r"N:\rulletrappen\footage\q005.0\anim\kill_keys.ma")
TEXT = []

kill_shit = 0
for line in FILE.lines():
	if line.startswith('createNode reference'):
		kill_shit = 1
		TEXT.append('\n\n\n' + ('/'*80) + '\n\n\n' + line)
		print 'START', line
	elif kill_shit:
		if not line.startswith('\t'):
			kill_shit = 0
			print 'START NEW', line
			TEXT.append(line)
##		elif kill_shit < 2:
##			kill_shit += 1
##			TEXT.append(line)
##			prinxt 'INCLUDE', line
		else:
			kill_shit += 1
			#TEXT.append('// '+line)
	else:
		TEXT.append(line)

Path(r"N:\rulletrappen\footage\q005.0\anim\kill_keys_CLEANED.ma").write('\n'.join(TEXT))