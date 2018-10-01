import time

class GlobalTimer(object):
	__shared_state = {}

	def __init__(self, operation):
		if operation not in self.__shared_state:
			self.__shared_state[operation] = {
			    'time': time.time(),
			    'total_time': time.time(),
			    'messages': [],
			    'operation': operation
			}
		self.__dict__ = self.__shared_state[operation]

##	def start(self, ):
##		self.operation = operation
##		self.sourcefile = sourcefile
##		self.time = self.total_time = time.time()
##		return self

	def log(self, message):
		time_passed = time.time()-self.time
		total_time_passed = time.time()-self.total_time
		self.messages.append((time_passed, total_time_passed, message))
		print('# [{operation}] {0:.1f} sec ({1:.1f} total): {2}'
		      .format(operation=self.operation, *self.messages[-1]))
		self.time = time.time()

	def reset(self, which):
		if which=='all':
			self.__shared_state.clear()
		else:
			self.__shared_state.pop(self.operation)

	def echo(self, reset=False, reset_all=False):
		print('\n\n#==============================================================')
		print(' Timing report. If this took a shitload of time,'
		       '\n please mail the text below to Jo:\n')
		for operation in sorted(self.__shared_state.keys()):
			messages = self.__shared_state[operation]['messages']
			if messages:
				print('#..............................................................')

				for msg in messages:
					print('   [{operation}] {0:.1f} sec ({1:.1f} total): {2}'
					  .format(operation=operation, *msg))
		print('# ==============================================================')
		if reset_all:
			self.reset('all')
		elif reset:
			self.reset(self.operation)

if __name__=='__main__':
	logger1 = GlobalTimer('balle')
	logger2 = GlobalTimer('pisse')
	logger1.log('1a')
	time.sleep(0.1)
	logger1.log('1b')
	logger2.log('2a')

	time.sleep(0.1)
	logger2.log('2b')
	time.sleep(0.1)
	logger2.log('2c')
	time.sleep(0.1)
	logger1.log('1c')
	logger2.log('1d')

	logger1.echo()
	logger2