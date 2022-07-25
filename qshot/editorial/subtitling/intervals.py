from qshot.qsix import long
from qshot.qsix import unicode

# Utilities
is_number = lambda x: isinstance(x, (int, long, float, complex, bool)) # nice.
def is_interval(x):
	# Oh dear
	return hasattr(x, "__len__") and len(x) == 2 and not isinstance(x, (str, unicode, buffer))

class Interval(object):
	"""Generic intervals
	
	Interval((a, b))
	Interval(a, b)
	Interval(different_interval)
	"""  
	__slots__ = ("a", "b")
	def __init__(self, points, n2=False):
		"""Initialize an interval. Will sort if necessary"""
		if n2 == False:
			assert len(points)==2
		else:
			points = [points, n2]
		assert points[1] >= points[0]
		self.a = points[0]
		self.b = points[1]

	def __getitem__(self, n):
		if n == 0:
			return self.a
		if n == 1:
			return self.b
		raise IndexError("n must be 0 or 1, was {}".format(repr(n)))

	def __setitem__(self, n, v):
		# Make sure it's sorted
		if n == 0:
			if v > self.b:
				self.a = self.b
				self.b = v
			else:
				self.a = v
			return
		elif n == 1:
			if v < self.a:
				self.b = self.a
				self.a = v
			else:
				self.b = v
			return
		raise IndexError("n must be 0 or 1, was {}".format(repr(n)))

	def __contains__(self, v):
		"Tests if value or interval is completely inside this interval"
		return self.contains(v)

	def __iter__(self):
		return [self.a, self.b].__iter__()

	def __eq__(self, v):
		return (self.a == v[0]) and (self.b == v[1])

	def __repr__(self):
		return "Interval(%r, %r)" % (self.a, self.b)

	def __cmp__(self, v):
		if type(v) == Interval or v.__iter__:
			if self.a < v[0]:
				return -1
			elif self.a < v[0]:
				return 0
			else:
				return 1
		if self.a < v:
			return -1
		elif self.a < v:
			return 0
		else:
			return 1

	def __len__(self):
		return 2 # No exceptions to this

	def length(self):
		# Returns the absolute length of the interval
		return abs(self.b-self.a)

	def hit(self, point):
		"Get ratio of point to interval intersection. Not clamped."
		#assert is_number(point)
		return (float(point)-self.a)/self.length()

	def touch_point(self, v):
		"""Test if a point is touching or inside interval"""
		return (v >= self.a) and (v <= self.b)

	def contains_interval(self, v):
		"""Test if an interval is completely inside this interval"""
		return (v[0] >= self.a) and (v[0] <= self.b) \
			and (v[1] >= self.a) and (v[1] <= self.b)

	def touch_interval(self, v):
		"Test if an interval overlap or touch this interval in any way."
		a = v[0]
		b = v[1]
		if self.touch_point(a) or self.touch_point(b):
			return True
		if a < self.a and b > self.b:
			return True
		return False

	def overlap_interval(self, v):
		"Test if an interval overlap this interval. This means touching one side is not enough."
		if self.contains_interval(v):
			return True
		a = v[0]
		b = v[1]
		if a < self.a and b > self.b:
			return True
		if ((a >= self.a) and (a < self.b)) and b > self.b:
			return True
		if ((b > self.a) and (a <= self.b)) and a < self.a:
			return True
		return False

	def contains(self, v):
		"Tests if value or interval is completely inside this interval"
		if is_interval(v):
			return self.contains_interval(v)
		else:
			return self.touch_point(v)

	def touch(self, v):
		""""Tests if an interval or value is (partially) inside this interval
		a.touch(Interval(0, 1))
		a.touch((0, 1))
		a.touch(0.5)
		"""
		if is_interval(v):
			return self.touch_interval(v)
		else:
			return self.touch_point(v)

	def overlap(self, v):
		"Test if an interval overlap this interval. This means touching one side is not enough."
		if is_interval(v):
			return self.overlap_interval(v)
		else:
			return self.touch_point(v)

	def crop(self, i):
		# zero-length case, not implemented
		# if self.touch() and not self.overlap(): ...
		# It's outside, and it should be dropped
		if not self.overlap(i):
			return False
		# It's completely inside, and it is the same
		if i.contains_interval(self):
			return True
		# Some cropping
		if i.a <= self.a:
			na = self.a
		else:
			na = i.a
		if i.b >= self.b:
			nb = self.b
		else:
			nb = i.b
		self.a = na
		self.b = nb
		return True

	def move(self, amount):
		#assert is_number(amount)
		self.a += amount;
		self.b += amount;

	#def expand(self, v):
	#  assert is_interval(v) # Could make sense however

	#def copy(self):
	#  return Interval(self.a, self.b)

def test_intervals():
	# Basics
	i1 = Interval((1,2))
	i2 = Interval(3,4)
	i3 = Interval(1.2,1.5)
	# is sortable
	l = [i2,i1,i3]
	l.sort()
	# Always length 2
	assert len(i1) == 2
	# equal, greater, less tahn
	assert i1 < i2                     
	assert i2 > i1
	assert i1 == i1
	# test if a value is inside the interval
	assert 1.5 in i1
	assert not 1 in i2
	# test is inclusive
	assert 1 in i1
	assert 2 in i1
	# test if a range is (completely) inside another
	assert i3 in i1
	assert not i2 in i1
	# Test if point is touching. 
	i = Interval(1, 2)
	t = [(0, False), (1, True), (1.5, True), (2, True), (3, False)] # All five test cases, note it is inclusive
	for v, b in t:
		assert i.touch_point(v) == b
	# iterable
	assert len([x for x in i3]) == 2
	# comparison with tuples or lists
	assert (1,2) == i1
	assert (1.1,2) != i1
	# Intersection stuff
	# .hit returns a ratio of where it hit
	assert Interval(5, 10).hit(10) == 1.0
	assert Interval(5, 10).hit(5) == 0.0
	assert Interval(5, 10).hit(5+2.5) == 0.5
	# intersection hit
	# Contains
	mid = Interval(25, 75)
	contain_cases = (
		# Both sides
		((0, 10), False),   ((90, 100), False), 
		# All cases on the start
		((0, 25), False),   ((0, 50), False), 
		((0, 75), False),   ((0, 100), False),
		# From the inside to end
		((25, 100), False), ((50, 100), False),
		((75, 100), False),
		# All inside
		((30, 40), True),   ((50, 75), True),
		((25, 50), True),   ((25, 75), True),
		)
	for v, b in contain_cases:
		assert Interval(mid).contains(v) == b
	# Touch
	mid = Interval(25, 75)
	touch_cases = (
		# Both sides
		((0, 10), False),   
		((90, 100), False), 
		# All cases on the start
		((0, 25), True),  
		((0, 50), True), 
		((0, 75), True), 
		((0, 100), True),
		# From the inside to end
		((25, 100), True),
		((50, 100), True),
		((75, 100), True),
		# All inside
		((30, 40), True),
		((50, 75), True),
		((25, 50), True),
		((25, 75), True),
		)
	for v, b in touch_cases:
		assert Interval(v).touch(mid) == b
	# Overlap
	mid = Interval(25, 75)
	overlap_cases = (
		# Both sides
		((0, 10), False),   
		((90, 100), False), 
		# All cases on the start
		((0, 25), False),  
		((0, 50), True), 
		((0, 75), True), 
		((0, 100), True),
		# From the inside to end
		((25, 100), True),
		((50, 100), True),
		((75, 100), False),
		# All inside
		((30, 40), True),
		((50, 75), True),
		((25, 50), True),
		(mid, True),
		)
	for v, b in overlap_cases:
		assert Interval(v).overlap(mid) == b
	# Crop
	mid = Interval(25, 75)
	overlap_cases = (
		# Both sides
		((0, 10), (0, 10), False),   
		((90, 100), (90, 100), False), 
		# All cases on the, (0, 10) start
		((0, 25), (0, 25), False),  
		((0, 50), (25, 50), True), 
		((0, 75), (25, 75), True), 
		((0, 100), (25, 75), True),
		# From the inside to, (0, 10) end
		((25, 100), (25, 75), True),
		((50, 100), (50, 75), True),
		((75, 100), (75, 100), False),
		# All inside
		((30, 40), (30, 40), True),
		((50, 75), (50, 75), True),
		((25, 50), (25, 50), True),
		((25, 75), (25, 75), True),
		)
	for v, nv, b in overlap_cases:
		i = Interval(v)
		nb = i.crop(mid)
		assert (i.a, i.b) == nv # New value
		assert nb == b # If it's changed
	# Move
	a = Interval(0, 50)
	a.move(50)
	assert a == Interval(50, 100)
	# Expand
	if 0:
		a = Interval(5, 10)
		b = Interval(20, 25)
		a.expand(b)
	# Other types
	# String is maybe not very useful since methods such as .length, .hit and .move won't work.
	cf = Interval("c", "f")
	assert Interval("d", "e") in cf
	assert Interval("k", "r") not in cf
	assert "e" in cf
	# Try encyclopedia-like ranges
	ccf = Interval("cc", "f")
	assert "ca" not in ccf
	assert "cd" in ccf

if __name__=="__main__":
	test_intervals()