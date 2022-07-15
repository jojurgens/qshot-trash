##def run_with_coverage(func):
##	def wrapper(*args, **kw):
##		import coverage
##		from qshot import Path
##		cov_dir = Path(__file__).parent / 'coverage'
##		cov_dir.mkdir()
##		cov_dir = str(cov_dir)
##		cov = coverage.coverage()
##		cov.start()
##
##		res = func(*args, **kw)
##
##		cov.stop()
##		cov.html_report(directory=cov_dir)
##		print(cov_dir)
##		Path(cov_dir).startfile()
##
##		return res
##	return wrapper