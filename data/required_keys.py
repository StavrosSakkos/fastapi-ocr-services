from data.config_enum import ConfigEnum, ConfigGroup

class RequiredKeys:
	TESSEROCR_KEYS: tuple[str, ...] = tuple(
		k.key for k in ConfigEnum if k.group == ConfigGroup.TESSEROCR
	)

	OCR_SETTINGS_KEYS: tuple[str, ...] = tuple(
		k.key for k in ConfigEnum if k.group == ConfigGroup.OCR_SETTINGS
	)

	OCR_CONFIG_KEYS: tuple[str, ...] = tuple(
		k.key for k in ConfigEnum if k.group == ConfigGroup.OCR_CONFIG
	)
