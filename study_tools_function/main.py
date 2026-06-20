import re
import functions_framework
from flask import jsonify


@functions_framework.http
def study_tools(request):
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")

    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)
    character_count = len(text)
    estimated_reading_minutes = round(word_count / 200, 2) if word_count else 0

    return jsonify({
        "word_count": word_count,
        "character_count": character_count,
        "estimated_reading_minutes": estimated_reading_minutes,
        "tool_used": "Cloud Function study_tools"
    })