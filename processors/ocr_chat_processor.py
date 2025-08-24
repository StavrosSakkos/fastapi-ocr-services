from typing import Any, ClassVar

from PIL import Image
from pytesseract import TesseractError
import numpy
import cv2
import tesserocr

from data import (
	Box,
	ConfigEnum,
	ConfigGroup,
	Label,
	LabelCategory,
	Point,
	RequiredKeys,
	OCRResult,
	TesseractResult
)

class OCRChatProcessor:

	INTERPOLATION_MAP: dict[int, int] = {
		0: cv2.INTER_NEAREST,
		1: cv2.INTER_LINEAR,
		2: cv2.INTER_CUBIC,
		3: cv2.INTER_AREA,
		4: cv2.INTER_LANCZOS4,
		5: cv2.INTER_LINEAR_EXACT
	}
	TESSEDIT_CHAR_WHITELIST: ClassVar[str] = ConfigEnum.TESSEDIT_CHAR_WHITELIST.key

	def __init__(
		self,
		ocr_config: dict[str, Any],
		tesserocr_config: dict[str, Any],
		chat_types: dict[str, set[str]],
		color_labels: dict[str, list[int]],
		mode: str = "Chat"
	) -> None:
		self.ocr_config = ocr_config
		self.color_labels = color_labels
		self.white_list = tesserocr_config[self.TESSEDIT_CHAR_WHITELIST][mode]

		for key_enum in (
			ConfigEnum.TESSDATA_PATH,
			ConfigEnum.RIL_MODE,
			ConfigEnum.LANG
		):
			setattr(self, key_enum.key.lower(), tesserocr_config[key_enum.key])

		for key_enum in ConfigEnum:
			if (key_enum.group == ConfigGroup.OCR_CONFIG and
					key_enum.key != ConfigEnum.CHATLOG_SETTINGS.key):
				setattr(self, key_enum.key.lower(), ocr_config[key_enum.key])

		self.chatlog_settings = ocr_config[ConfigEnum.CHATLOG_SETTINGS.key]
		self.downscale_factor = 1 + self.chatlog_settings.get(
			ConfigEnum.MAG_RATIO.key, 0
		) * self.scaling_multiplier

		self.color_values = numpy.array(list(color_labels.values()), dtype=float)
		self.color_names = list(color_labels.keys())

		self.chat_category = chat_types[LabelCategory.CHAT.value]
		self.system_category = chat_types[LabelCategory.SYSTEM.value]

	def extract(
		self,
		input_image: numpy.ndarray,
		create_paragraphs: bool = True,
	) -> OCRResult:
		if input_image is None or input_image.size == 0:
			raise ValueError("Input image is empty or invalid")

		masked_image = self._apply_mask(input_image)
		processed_image = self._create_processed_image(masked_image)
		processed_pil_image = Image.fromarray(processed_image)
		
		raw_texts, raw_boxes, raw_confidences = self._get_data_tesserocr(
			processed_pil_image
		)

		if not raw_texts:
			return OCRResult(texts = [], boxes = [], types = [])

		ocr_result = TesseractResult(raw_texts, raw_boxes, raw_confidences)

		if self.ril_mode == 2:
			ocr_result = self._merge_words_to_lines(ocr_result)

		if create_paragraphs and not self.ril_mode == 1:
			ocr_result = self._merge_indented_lines(
				ocr_result.texts,
				ocr_result.boxes,
				ocr_result.confidences
			)

		translated_boxes = self._translate_boxes(ocr_result.boxes)
		text_types = self._identify_texts(masked_image, translated_boxes)

		#self._visualize_for_testing(input_image, translated_boxes)

		return OCRResult(
			texts = ocr_result.texts,
			boxes = translated_boxes,
			types = text_types
		)

	# RIL.PARA = 1 | RIL.WORD = 2 | RIL.TEXTLINE = 3
	def _get_data_tesserocr(
		self,
		pil_img: Image.Image,
	) -> TesseractResult:
		texts = []
		boxes = []
		confidences = []

		try:
			with tesserocr.PyTessBaseAPI(
				path = self.tessdata_path,
				lang = self.lang
			) as api:
				api.SetVariable(self.TESSEDIT_CHAR_WHITELIST, self.white_list)
				api.SetPageSegMode(tesserocr.PSM.SINGLE_BLOCK)
				api.SetImage(pil_img)
				api.Recognize()
				ri = api.GetIterator()

				if ri is None:
					return TesseractResult(
						texts = texts,
						boxes = boxes,
						confidences = confidences
					)

				level = self.ril_mode

				while True:
					line = ri.GetUTF8Text(level)
					conf = ri.Confidence(level)
					box = ri.BoundingBox(level)
					if line and conf >= 0 and box:
						line = line.strip()
						x1, y1, x2, y2 = box
						boxes.append(Box(Point(x1, y1), Point(x2, y2)))
						texts.append(line)
						confidences.append(conf)

					if not ri.Next(level):
						break
		except TesseractError as e:
			print(f"Tesseract OCR error: {e}")
			return TesseractResult()
		return TesseractResult(
			texts = texts,
			boxes = boxes,
			confidences = confidences
		)

	def _merge_words_to_lines(self, result: TesseractResult) -> TesseractResult:
		data = list(zip(result.texts, result.boxes, result.confidences))
		if not data:
			return TesseractResult(texts = [], boxes = [], confidences = [])

		lines = []
		current_line = []
		
		for text, box, conf in data:
			if not current_line:
				current_line.append((text, box, conf))
				continue

			_, last_box, _ = current_line[-1]
			vertical_overlap = (
				min(box.bottom_right.y, last_box.bottom_right.y) 
				- max(box.top_left.y, last_box.top_left.y)
			)
			horizontal_gap = box.top_left.x - last_box.bottom_right.x

			if (
				vertical_overlap > 0
				or abs(box.top_left.y - last_box.top_left.y) <= self.line_gap
			) and horizontal_gap <= self.word_gap:
				current_line.append((text, box, conf))
			else:
				lines.append(current_line)
				current_line = [(text, box, conf)]

		if current_line:
			lines.append(current_line)

		final_texts: list[str] = []
		final_boxes: list[Box] = []
		final_confs: list[float] = []
		
		for line in lines:
			if not line:
				continue

			line.sort(key = lambda x: x[1].top_left.x)

			texts: list[str] = []
			confs: list[float] = []
			x1 = y1 = float('inf')
			x2 = y2 = float('-inf')
			
			for text, box, conf in line:
				texts.append(text)
				confs.append(conf)
				x1 = min(x1, box.top_left.x)
				y1 = min(y1, box.top_left.y)
				x2 = max(x2, box.bottom_right.x)
				y2 = max(y2, box.bottom_right.y)
			
			final_texts.append(" ".join(texts))
			final_boxes.append(Box(Point(x1, y1), Point(x2, y2)))
			final_confs.append(sum(confs) / len(confs) if confs else 0)

		return TesseractResult(
			texts = final_texts,
			boxes = final_boxes,
			confidences = final_confs
		)
	
	def _apply_mask(self, img: numpy.ndarray) -> numpy.ndarray:
		masked_img = img.copy()
		grayscale_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
		text_mask = cv2.threshold(
			grayscale_img,
			self.mask_threshold,
			255,
			cv2.THRESH_BINARY
		)[1]
		masked_img[text_mask == 0] = [0, 0, 0]
		
		brightness = cv2.cvtColor(masked_img, cv2.COLOR_BGR2GRAY)
		max_brightness = min(self.brightness_threshold, 255)
		
		lower_bound = numpy.array([0, 0, 0], dtype = numpy.uint8)
		upper_bound = numpy.array(
			[self.mask_offset, self.mask_offset, self.mask_offset],
			dtype = numpy.uint8
		)
		color_diff = cv2.absdiff(
			masked_img,
			cv2.cvtColor(brightness[:, :, None],cv2.COLOR_GRAY2BGR)
		)
		gray_mask = cv2.inRange(color_diff, lower_bound, upper_bound)
		gray_mask = (gray_mask == 255) & (brightness < max_brightness)
		masked_img[gray_mask] = [0, 0, 0]
		
		return masked_img
	
	def _create_processed_image(
		self,
		img: numpy.ndarray
	) -> numpy.ndarray:
		threshold, blur, mag_ratio, alpha, beta, order = (
			self.chatlog_settings[key] for key in RequiredKeys.OCR_SETTINGS_KEYS
		)
		grayscale_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
		thr_img = cv2.threshold(grayscale_img, threshold, 255, cv2.THRESH_BINARY)[1]

		if blur > 0:
			thr_img = cv2.GaussianBlur(thr_img, (2 * blur + 1, 2 * blur + 1), 0)
		
		processed_image = cv2.resize(
			thr_img,
			(0, 0),
			fx = 1 + mag_ratio * self.scaling_multiplier,
			fy = 1 + mag_ratio * self.scaling_multiplier,
			interpolation = self.INTERPOLATION_MAP.get(order, cv2.INTER_CUBIC)
		)

		processed_image = cv2.convertScaleAbs(
			processed_image,
			alpha = alpha,
			beta = beta
		)

		processed_image = cv2.cvtColor(processed_image, cv2.COLOR_GRAY2BGR)
		return processed_image

	def _merge_indented_lines(
		self,
		texts: list[str],
		boxes: list[Box],
		confidences: list[float]
	) -> TesseractResult:
		if not texts:
			return TesseractResult(texts, boxes, confidences)

		merged_texts = []
		merged_boxes = []
		merged_confidences = []

		base_indent = min(box.top_left.x for box in boxes)

		current_text = texts[0]
		current_box = boxes[0]
		current_conf_sum = confidences[0]
		current_conf_count = 1

		for i in range(1, len(texts)):
			indent = boxes[i].top_left.x - base_indent

			if indent > self.indent_threshold:
				current_text += " " + texts[i]
				current_box.bottom_right.x = max(
					current_box.bottom_right.x,
					boxes[i].bottom_right.x
				)
				current_box.bottom_right.y = max(
					current_box.bottom_right.y,
					boxes[i].bottom_right.y
				)
				current_conf_sum += confidences[i]
				current_conf_count += 1
			else:
				merged_texts.append(current_text)
				merged_boxes.append(current_box)
				merged_confidences.append(current_conf_sum / current_conf_count)

				current_text = texts[i]
				current_box = boxes[i]
				current_conf_sum = confidences[i]
				current_conf_count = 1

		merged_texts.append(current_text)
		merged_boxes.append(current_box)
		merged_confidences.append(current_conf_sum / current_conf_count)

		return TesseractResult(
			texts = merged_texts,
			boxes = merged_boxes,
			confidences = merged_confidences
		)
	
	def _identify_texts(
		self, masked_img: numpy.ndarray,
		boxes: list[Box]
	) -> list[Label]:
		labels = []
		height, width = masked_img.shape[:2]

		coords = numpy.array([
			[
				numpy.clip(box.top_left.y, 0, height),
				numpy.clip(box.bottom_right.y, 0, height),
				numpy.clip(box.top_left.x, 0, width),
				numpy.clip(box.bottom_right.x, 0, width)
			]
			for box in boxes
		], dtype = int)

		for y1, y2, x1, x2 in coords:
			region = masked_img[y1:y2, x1:x2]
			labels.append(self._identify_text(region))

		return labels

	def _identify_text(self, img: numpy.ndarray) -> Label:
		non_black_pixels = img[numpy.any(img != [0, 0, 0], axis = -1)]
		if non_black_pixels.size == 0:
			return Label()

		avg_color_bgr = numpy.mean(non_black_pixels, axis = 0)
		avg_color_rgb = avg_color_bgr[::-1]

		distances = numpy.linalg.norm(self.color_values - avg_color_rgb, axis = 1)
		min_idx = numpy.argmin(distances)
		min_distance = distances[min_idx]
		closest_label = self.color_names[min_idx]

		if min_distance <= self.color_tolerance:
			if closest_label in self.system_category:
				category = LabelCategory.SYSTEM
			elif closest_label in self.chat_category:
				category = LabelCategory.CHAT
			else:
				category = LabelCategory.OTHER

			return Label(
				name = closest_label,
				rgb = tuple(int(x) for x in avg_color_rgb),
				confidence = max(0, 1 - (min_distance / self.color_tolerance)),
				category = category
			)

		return Label(
			name = closest_label,
			rgb = tuple(int(x) for x in avg_color_rgb.tolist()),
			confidence = max(0, 1 - (min_distance / (2 * self.color_tolerance))),
			category = LabelCategory.OTHER
		)

	def _translate_boxes(
		self,
		boxes: list[Box],
		top_left_corner: list[int] | None = None
	) -> list[Box]:
		if top_left_corner is None:
			top_left_corner = [0, 0]

		def scale_point(point: Point) -> Point:
			return Point(
				int(top_left_corner[0] + point.x / self.downscale_factor),
				int(top_left_corner[1] + point.y / self.downscale_factor)
			)

		return [
			Box(
				scale_point(box.top_left),
				scale_point(box.bottom_right)
			)
			for box in boxes
		]
	
	def _visualize_for_testing(
		self,
		input_image: numpy.ndarray,
		boxes: list[Box]
	) -> None:
		color = (0, 255, 0)
		thickness = 1
		image_with_rectangles = input_image.copy()
		for box in boxes:
			current_box = box.as_list()
			top_left = current_box[0]
			bottom_right = current_box[1]
			cv2.rectangle(image_with_rectangles, top_left, bottom_right, color, thickness)
		cv2.imshow("OCR Result", image_with_rectangles)
		if cv2.waitKey(1) == ord('q'):
			cv2.destroyWindow("OCR Result")
