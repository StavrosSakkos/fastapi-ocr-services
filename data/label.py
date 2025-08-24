from dataclasses import dataclass

from data.label_category import LabelCategory

@dataclass(eq = False)
class Label:
	name: str = "Unknown"
	rgb: tuple[int, int, int] = (0, 0, 0)
	confidence: float = 0.0
	category: LabelCategory = LabelCategory.OTHER

	def __eq__(self, other):
		if not isinstance(other, Label):
			return False
		return self.name == other.name

	def __hash__(self):
		return hash(self.name)
