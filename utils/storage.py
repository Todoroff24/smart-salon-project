import json
import os
import tempfile


def load_json(file):

    if not os.path.exists(file):
        return []

    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_json(file, data):

    # atomic write
    fd, temp_path = tempfile.mkstemp()

    with os.fdopen(fd, "w", encoding="utf-8") as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=4)

    os.replace(temp_path, file)