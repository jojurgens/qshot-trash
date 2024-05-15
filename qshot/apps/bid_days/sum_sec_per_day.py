"""

	Unfinished refactor. Might wanna restore support for days_adjust

"""
# pyright: reportRedeclaration=false
# pyright: reportAttributeAccessIssue=false

from __future__ import annotations, division
import sys, os

# --------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(os.path.abspath(__file__))
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	sys.path.insert(1, os.path.dirname(x))
# --------------------------------------------------

import qshot
from qshot.lib.prettytable import PrettyTable
from qshot import loggers
from qshot.sql.model import Sequence, Shot
from qshot import api
from qshot.apps.bid_days import settings

if qshot.TYPE_CHECKING:
	from typing import Union, Optional as opt
	import qshot.api.typehint_helpers as tp

LOG = loggers.getLogger('qshot.bid_days')


class SequenceBid(object):
	"""
	Calculates bid days for layout or anim tasks

	* Determines the bid for each shot based on its length and `sec_per_day` attribute.
	* Sums the bid days for all shots in a sequence to determine the total bid days for the sequence.
	* Updates the bid days - as well as `worked` and `remain` on sequence tasks.
	 Coopies the values to the corresponding shot tasks.

	Calculates the bid days for each shot in the sequence. Bid days represent the amount of
	time needed to complete a shot based on its length and the `sec_per_day`/`sec_per_day_layout`
	attribute. This defines how many seconds of the shot can be handled per day. If `sec_per_day`
	is not set for a shot, a default value specific to the task step (layout or animation) is used.

	Parameters:
	- step (str): The production step ('layout' or 'anim').
	- default_sec_per_day (float): The default seconds per day if not specified at the shot level.
	- fps (float): Frames per second; used to convert frame length to time in seconds.

	Returns:
	- list[float]: A list of float values, each representing the bid days for a shot.

	Example:
	- Assume each shot is 100 frames long, total sequence length is 1000 frames, and `sec_per_day` is 2.
	- fps is 25 frames per second.
	- For a 100 frame shot, the time in seconds is 100 frames / 25 fps = 4 seconds.
	- If `sec_per_day` is 2, then bid days = 4 seconds / 2 sec/day = 2 days.
	- The sequence has 10 shots, so the total bid days would be 10 shots * 2 days = 20 days.
	"""
	def __init__(
		    self,
			sequence: api.typehint_helpers.ResolvableSequence,
			step: str,
			default_sec_per_day_layout=0.0,
			default_sec_per_day_anim=0.0,
		):
		self.changes = []
		self.step = step
		self.default_sec_per_day_anim = default_sec_per_day_anim
		assert isinstance(step, str), TypeError
		self._prefix = '%s %s:' % (sequence.code, step)

		self.messages = []
		self.changes = []
		self.bid_days = None

		foo = self._fetch(sequence)
		self.sequence:        Sequence   = foo['sequence']
		self.shots:           list[Shot] = foo['shots']
		self._skip_omitted:   list[Shot] = foo['skip_omitted']
		self._skip_nolength:  list[Shot] = foo['skip_nolength']

		defaults = settings.DEFAULT_SEC_PER_DAY
		self.default_sec_per_day_layout = (
			default_sec_per_day_layout
			or defaults.get(sequence.project.code, defaults['default'])['layout']
		)
		self.default_sec_per_day_anim = (
			default_sec_per_day_anim
			or defaults.get(sequence.project.code, defaults['default'])['anim']
		)

		self.fps = self._get_fps()
		self.bid_days: float = sum(self.get_bid_days())


	def get_bid_days(self,
			step='',
			default_sec_per_day:float=None,
			fps:float=None,
		) -> list[float]:
		"""
		Calculates the bid days for each shot individuual shots by dividing the length
		in seconds by the shot's `sec_per_day` attribute (or a default value if not set).
		The bid value for the sequence is the sum of the values returned by this method.

		`steps`, `fps` and `default_sec_per_day` arguments are optional.
		"""
		step = step or self.step
		fps = fps or self.fps
		default_sec_per_day = default_sec_per_day or (
			self.default_sec_per_day_layout if step=='layout'
			else self.default_sec_per_day_anim
		)
		shot_bid_days = []
		for s in self.shots:
			shot_bid_days.append(
				self._calculate_shot_bid(s, step, fps, default_sec_per_day
				)
			)
		return shot_bid_days

	def _calculate_shot_bid(self, shot, step, fps, default_sec_per_day) -> float:
		return (
			shot.cut_duration / fps) / (
				self._sec_per_day(shot, step, default_sec_per_day)
			)

	def _fetch(self, sequence):
		seq_shots = []
		skip_omitted = []
		skip_nolength = []
		self.sequence = api.resolve_one('Sequence', sequence)
		for s in self.sequence.shots:
			if s.cut_duration in (None, 0):
				skip_nolength.append(s.code)
			elif s.status=='omit':
				skip_omitted.append(s.code)
			else:
				seq_shots.append(s)

		return {
			'sequence': sequence,
			'shots': seq_shots,
			'skip_omitted': skip_omitted,
			'skip_nolength': skip_nolength,
		}

	def _get_fps(self):
		"""Get the fps from the project, or use the default if not set.
		 Note that we only support one frame rate per project."""
		# FixMe: Change fps to float? Have never needed it, but you never know
		if self.sequence.project.fps:
			fps: int = self.sequence.project.fps
		else:
			print(self._prefix + (
				f'FPS not set on project {self.sequence.project.code}.'
				f' Using default ({qshot.constants.FPS_DEFAULT})'
			))
			fps:int = qshot.constants.FPS_DEFAULT
		return fps

	def _sec_per_day(self, shot, step, default, as_text=False) -> Union[str, float]:
		value = shot.sec_per_day_layout if step=='layout' else shot.sec_per_day
		#if as_text:
		#	return '{:.2f}'.format(value) if value else '*{:.2f}'.format(default)
		return value or default

	def table(self) -> str:
		"""Constructs a text-based table with shot details and bid day calculations."""
		table_columns = ['name', 'step', 'length', 'seconds', 'sec/day', 'calculation', 'result'] # , 'adjust', 'current', 'same', 'diff'
		TABLE = PrettyTable(table_columns)
		for c in table_columns:
			TABLE.align[c] = 'r'
		#sec_per_day = self._sec_per_day
		total = 0
		totals = []
		for s in self.shots:
			sec_per_day = self._sec_per_day(
				s, self.step,
				(self.default_sec_per_day_layout if self.step=='layout'
				 else self.default_sec_per_day_anim),
				as_text = True
			)
			shot_bid_value = (
				s.sec_per_day_layout
				if self.step=='layout' else self.step.sec_per_day
			)
			result = (s.cut_duration / self.fps) / sec_per_day
			booger = {
				'name': s.code,
				'step': self.step,
				'length': s.cut_duration,
				'seconds': round(s.cut_duration / self.fps, 3),
				'sec/day': '{:.2f}'.format(shot_bid_value) if shot_bid_value else '-',
				'calculation': (
					'({length} / {fps}) / {sec_per_day:.2f}{foo}'.format(
						length = s.cut_duration,
						fps = self.fps,
						sec_per_day = sec_per_day,
						foo = ' ' if shot_bid_value else '*'
					)
				),
				'result': '{:.3f}'.format(result),
			}
			total += result
			totals.append(result)
			TABLE.add_row([booger[c] for c in table_columns])

		TABLE.add_row([
			'', # name
			'', # step
			f'{sum([s.cut_duration for s in self.shots])} fr',  # length
			f'{sum([s.cut_duration / self.fps for s in self.shots]):.3f} sec',  # seconds
			'',  # sec/day
			'(frames/fps)/sec per day', # calculation
			f'{total:.3f} days' # result
		])

		text = [
			'',
			f'{self.step.upper()} Bid Days ({self.sequence.projectname}/{self.sequence.code}):',
			str(TABLE)
		]
		if self._skip_nolength:
			text.append('Skipped shots with no length: ' % ', '.join(self._skip_nolength))
		if self._skip_omitted:
			text.append('Skipped shots with status Omit: ' % ', '.join(self._skip_omitted))

##		if round(self.bid_days, 2) != round(self.seq_task.bid_days or 0, 2):
##			text.append(
##				f'Bid on {self.seq_task.code} need to be changed'
##				f' from {self.seq_task.bid_days or 0:.2f} to {self.bid_days:.2f} days'
##			)
##		else:
##			#text.append(
##			#	f'No change to bid days on {self.seq_task.code}'
##			#	f' - current value: ({self.seq_task.bid_days or 0:.2f} sec/day)'
##			#)
##			text.append('No changes')

		return '\n'.join(text)