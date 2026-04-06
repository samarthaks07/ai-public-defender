import easyocr
import re
from pdf2image import convert_from_path
import tempfile
import os

reader = easyocr.Reader(['en','hi'], gpu=False)

def analyze_document(file_path, content_type):
    text = ""
    if "image" in content_type:
        result = reader.readtext(file_path, detail=0, paragraph=True)
        text = "\n".join(result)
    elif "pdf" in content_type:
        images = convert_from_path(file_path)
        for img in images:
            with tempfile.NamedTemporaryFile(suffix=".jpg") as tmp:
                img.save(tmp.name, "JPEG")
                res = reader.readtext(tmp.name, detail=0, paragraph=True)
                text += "\n".join(res) + "\n"
    else:
        return "", {"error": "Unsupported file type"}
    info = extract_key_info(text)
    return text, info

def extract_key_info(text):
    info = {}
    match = re.search(r'([A-Z]{1,3}\.?[\s]*No\.?\s*[\d]+/[12]\d{3})', text, re.I)
    if match:
        info["case_number"] = match.group(1)
    courts = ["District Court", "Civil Judge", "High Court", "Rent Tribunal", "Consumer Court"]
    for court in courts:
        if court.lower() in text.lower():
            info["court_name"] = court
            break
    dates = re.findall(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b', text)
    if dates:
        info["dates"] = dates
    amounts = re.findall(r'[₹Rs.]+[\s]*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text)
    if amounts:
        info["amounts"] = amounts
    return info