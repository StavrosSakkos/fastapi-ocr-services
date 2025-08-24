from dataclasses import dataclass

@dataclass
class Point:
	x: int
	y: int

@dataclass
class Box:
	top_left: Point
	bottom_right: Point

	def as_list(self) -> list[list[int]]:
		return [
			[self.top_left.x, self.top_left.y],
			[self.bottom_right.x, self.bottom_right.y]
		]
