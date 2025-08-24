from collections import deque, defaultdict
from datetime import datetime, timezone
from threading import Lock
from typing import Optional

from data import Message, OCRResult

class ChatHistory:
	
	def __init__(
		self,
		color_labels: dict[str, list[int]],
		max_messages: int = 50
	) -> None:
		self.color_labels = color_labels
		self.max_messages = max_messages
		self._messages = defaultdict(lambda: deque(maxlen = self.max_messages))
		self._last_ocr_result = OCRResult()
		self._last_added_messages = []
		self._lock = Lock()

	def _add_message(self, message: Message) -> None:
		with self._lock:
			self._messages[message.message_type].append(message)

	def _find_new_messages(
		self,
		new_ocr_result: OCRResult,
		timestamp: Optional[datetime] = None
	) -> list[Message]:
		if not new_ocr_result.texts:
			return []
		if len(new_ocr_result.texts) != len(new_ocr_result.types):
			return []

		match_indexes = []
		texts = new_ocr_result.texts
		types = new_ocr_result.types
		timestamp_mode = timestamp or datetime.now(timezone.utc)

		added_messages = [
			Message(text, message_type, timestamp_mode)
			for text, message_type in zip(texts, types)
		]

		if not self._last_added_messages:
			self._last_added_messages = added_messages
			return added_messages

		for index in range(len(added_messages) - 1, -1, -1):
			if added_messages[index].is_similar_to(self._last_added_messages[-1]):
				match_indexes.append(index)

		for index in match_indexes:
			i = index
			j = len(self._last_added_messages) - 1
			while i >= 0 and j >= 0:
				if not added_messages[i].is_similar_to(self._last_added_messages[j]):
					break
				i -= 1
				j -= 1
			if j < 0:
				match_indexes = [index]
				break

		self._last_added_messages = added_messages

		if not match_indexes:
			return added_messages
		return added_messages[match_indexes[0] + 1:]

	def add_new_messages(self, new_ocr_result: OCRResult) -> list[Message]:
		with self._lock:
			new_messages = self._find_new_messages(new_ocr_result)
			
			for msg in new_messages:
				self._messages[msg.message_type].append(msg)

			if new_messages:
				self._last_ocr_result = new_ocr_result

			return new_messages

	def get_all_messages(self) -> list[Message]:
		with self._lock:
			all_messages = []
			for msg_list in self._messages.values():
				all_messages.extend(msg_list)
			return all_messages

	def get_messages_by_type(self, message_type_name: str) -> list[Message]:
		with self._lock:
			for label, messages in self._messages.items():
				if label.name == message_type_name:
					return list(messages)
			return []

	def reset(self) -> None:
		with self._lock:
			self._last_ocr_result = OCRResult()
			self._last_added_messages = []
			self._messages.clear()
