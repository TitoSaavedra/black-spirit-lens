import json
import os
from difflib import SequenceMatcher


DROPS_FILE = 'drops.json'
SIMILARITY_THRESHOLD = 0.95


def load_drops():
    if os.path.exists(DROPS_FILE):
        with open(DROPS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_drops(drops):
    with open(DROPS_FILE, 'w', encoding='utf-8') as f:
        json.dump(drops, f, indent=2, ensure_ascii=False)


def find_similar_item(item_name, drops):
    if item_name in drops:
        return item_name

    best_match = None
    best_ratio = 0

    for existing_item in drops.keys():
        ratio = SequenceMatcher(None, item_name.lower(), existing_item.lower()).ratio()
        if ratio > best_ratio and ratio >= SIMILARITY_THRESHOLD:
            best_ratio = ratio
            best_match = existing_item

    return best_match


def add_drop(item_name, quantity):
    drops = load_drops()

    similar_item = find_similar_item(item_name, drops)

    if similar_item:
        drops[similar_item] += quantity
        used_name = similar_item
    else:
        drops[item_name] = quantity
        used_name = item_name

    save_drops(drops)
    return drops[used_name], used_name
