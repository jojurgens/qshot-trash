if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

	import qshot.programs.qube.qube_cache as qube_cache
	qube_cache.run()

	import qshot.programs.qube.scripts.set_rendertask_status as set_rendertask_status
	set_rendertask_status.run()
	print('Done')