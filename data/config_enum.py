from enum import Enum
from typing import Type, Union, Tuple

class ConfigGroup(Enum):
	OCR_CONFIG = "ocr_config"
	OCR_SETTINGS = "ocr_settings"
	TESSEROCR = "tesserocr"

class ConfigEnum(Enum):
	# value = (key_name, expected_type, group)
	CHATLOG_SETTINGS = ("chatlog_settings", dict, ConfigGroup.OCR_CONFIG)
	WORD_GAP = ("word_gap", (int, float), ConfigGroup.OCR_CONFIG)
	LINE_GAP = ("line_gap", (int, float), ConfigGroup.OCR_CONFIG)
	MASK_OFFSET = ("mask_offset", (int, float), ConfigGroup.OCR_CONFIG)
	BRIGHTNESS_THRESHOLD = ("brightness_threshold", (int, float), ConfigGroup.OCR_CONFIG)
	SCALING_MULTIPLIER = ("scaling_multiplier", (int, float), ConfigGroup.OCR_CONFIG)
	COLOR_TOLERANCE = ("color_tolerance", (int, float), ConfigGroup.OCR_CONFIG)
	MASK_THRESHOLD = ("mask_threshold", (int, float), ConfigGroup.OCR_CONFIG)
	INDENT_THRESHOLD = ("indent_threshold", (int, float), ConfigGroup.OCR_CONFIG)

	THRESHOLD = ("threshold", (int, float), ConfigGroup.OCR_SETTINGS)
	BLUR = ("blur", (int, float), ConfigGroup.OCR_SETTINGS)
	MAG_RATIO = ("mag_ratio", (int, float), ConfigGroup.OCR_SETTINGS)
	ALPHA = ("alpha", (int, float), ConfigGroup.OCR_SETTINGS)
	BETA = ("beta", (int, float), ConfigGroup.OCR_SETTINGS)
	ORDER = ("order", (int, float), ConfigGroup.OCR_SETTINGS)

	TESSEDIT_CHAR_WHITELIST = (
		"tessedit_char_whitelist",
		dict,
		ConfigGroup.TESSEROCR
	)
	TESSDATA_PATH = ("tessdata_path", str, ConfigGroup.TESSEROCR)
	RIL_MODE = ("ril_mode", int, ConfigGroup.TESSEROCR)
	LANG = ("lang", str, ConfigGroup.TESSEROCR)
	CONFIG = ("config", str, ConfigGroup.TESSEROCR)

	@property
	def key(self) -> str:
		return self.value[0]

	@property
	def key_type(self) -> Union[Type, Tuple[Type, ...]]:
		return self.value[1]

	@property
	def group(self) -> ConfigGroup:
		return self.value[2]
