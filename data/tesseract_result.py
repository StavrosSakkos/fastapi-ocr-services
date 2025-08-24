from dataclasses import dataclass, field
from typing import List

from data.box import Box

@dataclass
class TesseractResult:
	"""
	texts:  [line1, line2, …]
	boxes: [[[x1,y1], [x2,y2]], …]
	types:  [conf1, conf2, …]
	"""
	texts: List[str] = field(default_factory = list)
	boxes: List[Box] = field(default_factory = list)
	confidences: List[float] = field(default_factory = list)

	def __iter__(self):
		return iter((self.texts, self.boxes, self.confidences))
