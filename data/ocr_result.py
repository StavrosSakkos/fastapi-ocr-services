from dataclasses import dataclass, field

from data.box import Box
from data.label import Label

@dataclass
class OCRResult:
	"""
	texts:  [line1, line2, …]
	boxes: [[[x1,y1], [x2,y2]], …]
	types:  [type1, type2, …]
	"""
	texts: list[str] = field(default_factory = list)
	boxes: list[Box] = field(default_factory = list)
	types: list[Label] = field(default_factory = list)

	def __iter__(self):
		return iter((self.texts, self.boxes, self.types))
		
	def serialize(self) -> dict[str, list[str] | list[Box] | list[Label]]:
		return {
			"texts": self.texts,
			"boxes": self.boxes,
			"types": self.types,
		}
