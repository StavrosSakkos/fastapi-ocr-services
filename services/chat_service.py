from typing import Any

import numpy
import cv2

from data import ConfigEnum, ConfigGroup, OCRResult
from processors import OCRChatProcessor
from services.config_validator import ConfigValidator

class ChatService:
	def __init__(
		self,
		tesserocr_config: dict[str, str],
		ocr_config: dict[str, Any],
		chat_types: set[str],
		color_labels: dict[str, tuple[int, int, int]]
	) -> None:
		self._validate_config(
			ocr_config = ocr_config,
			tesserocr_config = tesserocr_config
		)
		self.processor = OCRChatProcessor(
			ocr_config = ocr_config,
			tesserocr_config = tesserocr_config,
			chat_types = chat_types,
			color_labels = color_labels
		)

	def _validate_config(
		self,
		ocr_config: dict[str, Any],
		tesserocr_config: dict[str, str]
	) -> None:
		ocr_validator = ConfigValidator(
			[e for e in ConfigEnum if e.group == ConfigGroup.OCR_CONFIG]
		)
		settings_validator = ConfigValidator(
			[e for e in ConfigEnum if e.group == ConfigGroup.OCR_SETTINGS]
		)
		tesserocr_validator = ConfigValidator(
			[e for e in ConfigEnum if e.group == ConfigGroup.TESSEROCR]
		)

		tesserocr_validator.validate(tesserocr_config, "tesserocr config")
		ocr_validator.validate(ocr_config, "OCR config")
		settings_validator.validate(
			ocr_config.get("chatlog_settings", {}), "OCR chatlog settings"
		)
	
	def perform_ocr(self, image_bytes: bytes) -> OCRResult:
		if not image_bytes:
			raise ValueError("Empty image bytes received.")
		
		np_arr = numpy.frombuffer(image_bytes, numpy.uint8)
		img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

		if img is None:
			raise ValueError("Invalid image")

		texts, boxes, types = self.processor.extract(img)

		return OCRResult(texts = texts, boxes = boxes, types = types)
