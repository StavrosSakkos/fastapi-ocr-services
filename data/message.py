from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import ClassVar
import re

from rapidfuzz.distance import Levenshtein

from data.label import Label
from data.label_category import LabelCategory

@dataclass
class Message:
	EMPTY_TEXT: ClassVar[str] = "Dummy"
	LEVENSHTEIN_MAX_DISTANCE: ClassVar[int] = 1

	raw_text: str = EMPTY_TEXT
	sender: str = field(init = False, default = EMPTY_TEXT)
	text: str = field(init = False, default = EMPTY_TEXT)
	message_type: Label = field(
		default_factory = lambda: Label()
	)
	timestamp: datetime = field(
		default_factory = lambda: datetime.now(timezone.utc)
	)

	def __post_init__(self) -> None:
		sender, text = self.extract_information(self.raw_text, self.message_type)
		self.sender = sender or self.EMPTY_TEXT
		self.text = text or self.EMPTY_TEXT

	def __eq__(self, other: object) -> bool:
		if not isinstance(other, Message):
			return False
		return (
			self.sender == other.sender and
			self.text == other.text and
			self.message_type.name == other.message_type.name
		)

	def __str__(self) -> str:
		timestamp = self.timestamp.strftime("%H:%M:%S")
		return f"[{timestamp}] {self.sender}: {self.text} ({self.message_type.name})"

	@classmethod
	def empty(cls) -> "Message":
		return cls(
			raw_text = "",
			message_type = Label(
				cls.EMPTY_TEXT,
				(0, 0, 0),
				0.0,
				LabelCategory.OTHER
			)
		)

	@classmethod
	def extract_information(cls, text: str, message_type: Label) -> tuple[str, str]:
		text = text.strip()
		if message_type.category == LabelCategory.SYSTEM:
			return message_type.name, text

		pattern = r"^(.{0,16}?)[:;|\-]\s?(.*)$"
		match = re.match(pattern, text)
		if match:
			sender, message = match.groups()
			sender = (sender or "").strip() or cls.EMPTY_TEXT
			return sender, message.strip()
		return cls.EMPTY_TEXT, text

	def is_similar_to(self, other: "Message") -> bool:
		if not self.text or not other.text or not self.sender or not other.sender:
			return False
		
		sender_similar = Levenshtein.distance(
			self.sender.lower(), other.sender.lower()
		) <= self.LEVENSHTEIN_MAX_DISTANCE

		text_similar = Levenshtein.distance(
			self.text.lower(), other.text.lower()
		) <= self.LEVENSHTEIN_MAX_DISTANCE

		type_similar = self.message_type.name == other.message_type.name

		return sender_similar and text_similar and type_similar

	def serialize(self) -> dict:
		return {
			"sender": self.sender,
			"text": self.text,
			"type": self.message_type.name,
			"category": self.message_type.category.value,
			"rgb": self.message_type.rgb,
			"confidence": round(self.message_type.confidence, 2),
			"timestamp": self.timestamp.strftime("%d-%m-%Y %H:%M:%S")
		}
