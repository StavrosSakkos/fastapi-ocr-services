from typing import Any
from data import ConfigEnum

class ConfigValidator:
	def __init__(self, enums: list[ConfigEnum]):
		self.enums = enums

	# In a future version i might be stricter by handling parameterized types manually
	# with (typing.get_origin / typing.get_args).
	# isinstance doesnt support parameterized generics
	def validate(self, config: dict[str, Any], config_name: str) -> None:
		for enum_member in self.enums:
			key = enum_member.key
			expected_type = enum_member.key_type
			
			if key not in config:
				raise ValueError(f"Missing required key '{key}' in {config_name}")
			
			value = config[key]

			if not isinstance(value, expected_type):
				raise TypeError(
					f"{config_name} key '{key}' must be of type {expected_type}, "
					f"got {type(value)}"
				)
