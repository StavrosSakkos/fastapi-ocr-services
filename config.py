COLOR_LABELS = {
	"Shout": (255, 112, 0),
	"Trade-Chat": (234, 162, 245),
	"Clan-Chat": (125, 117, 255),
	"Party-Chat": (0, 251, 0),
	"Chat": (220, 217, 220),
	"Hero-Chat": (64, 138, 255),
	"Private-Chat": (255, 0, 255),
	"Drops": (255, 251, 0),
	"Announcement": (128, 251, 255),
	"GM-Public": (0, 251, 255),
	"System": (176, 153, 121),
	"System-Info": (90, 173, 178),
	"Damage": (25, 178, 250),
	"Consumable": (204, 251, 153),
	"Background-Noise": (106, 106, 106)
}

CHAT_TYPES = {
	"System": {
		"Announcement",
		"Background-Noise",
		"GM-Public",
		"System",
		"System-Info",
		"Damage",
		"Consumable"
	},
	"Chat": {
		"Shout",
		"Trade-Chat",
		"Clan-Chat",
		"Party-Chat",
		"Chat",
		"Hero-Chat",
		"Private-Chat"
	}
}

TESSEROCR_CONFIG = {
	"tessdata_path": "D:/Tesseract-OCR/tessdata",
	"tessedit_char_whitelist": {
		"Chat": (
			"abcdefghijklmnopqrstuvwxyz"
			"ABCDEFGHIJKLMNOPQRSTUVWXYZ"
			"0123456789"
			" `~!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?"
		),
	},
	"lang": "eng",
	"config": "--psm 6",
	"ril_mode": 2,
}

OCR_CONFIG = {
	"mask_threshold": 104,
	"brightness_threshold": 200,
	"color_tolerance": 7.5,
	"scaling_multiplier": 0.1,
	"indent_threshold": 10,
	"word_gap": 20,
	"line_gap": 10,
	"mask_offset": 17,
	"chatlog_settings": {
		"threshold": 104,
		"blur": 0,
		"mag_ratio": 14,
		"alpha": 1.8,
		"beta": 14,
		"order": 2
	}
}
