from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException
from functools import wraps

import numpy
import cv2

from services import ChatService
from storage import ChatHistory
from config import (
	CHAT_TYPES,
	COLOR_LABELS,
	OCR_CONFIG,
	TESSEROCR_CONFIG
)

router = APIRouter(prefix = "/chat", tags = ["chat"])

chat_service = ChatService(
	ocr_config = OCR_CONFIG,
	tesserocr_config = TESSEROCR_CONFIG,
	chat_types = CHAT_TYPES,
	color_labels = COLOR_LABELS
)

chat_history = ChatHistory(
	color_labels = COLOR_LABELS,
	max_messages = 50
)

def safe(handler):
	@wraps(handler)
	async def wrapper(*args, **kwargs):
		try:
			return await handler(*args, **kwargs)
		except HTTPException:
			raise
		except ValueError as e:
			raise HTTPException(status_code = 400, detail = str(e))
		except Exception as e:
			raise HTTPException(status_code = 500, detail = "Internal server error")
	return wrapper

# POST /chat/messages -> Process image and add messages
# Note: Timestamps do not reflect the exact time of message appearance due to delays
# but they reliably indicate relative process order, which is useful for sorting them etc.
@router.post("/messages")
#@safe
async def add_messages(file: UploadFile = File(...)):
	contents = await file.read()
	np_arr = numpy.frombuffer(contents, numpy.uint8)
	img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

	if img is None:
		raise HTTPException(status_code = 400, detail = "Invalid image")

	result = chat_service.perform_ocr(contents)
	added_messages = chat_history.add_new_messages(result)

	return {
		"status": "success",
		"messages_added": len(added_messages),
		"has_text": bool(result.texts),
		"added": [str(message) for message in added_messages]
	}

# GET /chat/messages -> Get chat history (optionally filtered by type)
@router.get("/messages")
@safe
async def get_messages(message_type_name: Optional[str] = None):
	if message_type_name:
		messages = chat_history.get_messages_by_type(message_type_name)
	else:
		messages = chat_history.get_all_messages()

	serialized = [msg.serialize() for msg in messages]
	return {"status": "success", "messages": serialized}

# DELETE /chat/messages -> Clear chat history
@router.delete("/messages")
async def reset_messages():
	chat_history.reset()
	return {"status": "success", "message": "Chat history reset."}
