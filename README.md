
# FastAPI-based service using Tesseract (via tesserocr)

This project is a FastAPI-based service for offloading OCR from another system.
It is designed to extract data (like in-game chatlog) from screenshots and
it handles the OCR portion of a larger project on a separate machine.

##Features (current)

OCR pipeline using Tesseract (via tesserocr).
Processes screenshots of chat logs.
Labels messages based on their text color.
Maintains a running chat history.

##Roadmap

Extract additional player status information.
Detect and label targets by name.
Integrate with LLM to generate responses.

Usage examples will be included in upcoming versions as more features are implemented.
