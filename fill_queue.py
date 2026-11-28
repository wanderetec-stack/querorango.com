# -*- coding: utf-8 -*-
"""
GERADOR DE FILA - querorango.com
Mantém recipe_queue.json sempre abastecido com receitas únicas do banco mestre (104.728+ receitas).
"""
import os, sys, json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

QUEUE_FILE = os.path.join(BASE_DIR, "recipe_queue.json")
GOAL_MIN_QUEUE = 500  # Mantém pelo menos 500 receitas prontas na fila

from recipe_master_bank import get_deterministic_recipes

def get_published_slugs():
    """Lê todos os slugs já publicados no site"""
    slugs = set()
    receitas_dir = os.path.join(BASE_DIR, "receitas")
    if os.path.exists(receitas_dir):
        for cat in os.listdir(receitas_dir):
            cat_path = os.path.join(receitas_dir, cat)
            if os.path.isdir(cat_path):
                for slug in os.listdir(cat_path):
                    if os.path.isdir(os.path.join(cat_path, slug)):
                        slugs.add(slug)
    return slugs

def build_queue(target_size=GOAL_MIN_QUEUE):
    published = get_published_slugs()

    if os.path.exists(QUEUE_FILE):
        with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
            queue = json.load(f)
    else:
        queue = []

    # Remove da fila qualquer receita já publicada
    clean_queue = []
    seen = set(published)
    for item in queue:
        slug = item.get("slug", "")
        if slug and slug not in seen:
            seen.add(slug)
            clean_queue.append(item)
    queue = clean_queue

    needed = max(0, target_size - len(queue))
    added = 0
    if needed > 0:
        new_recipes = get_deterministic_recipes(needed, seen)
        queue.extend(new_recipes)
        added = len(new_recipes)

    with open(QUEUE_FILE, 'w', encoding='utf-8') as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)

    print(f"Fila atualizada: {len(queue)} receitas total ({added} novas adicionadas)")
    return len(queue), added

if __name__ == "__main__":
    total, added = build_queue()
    print(f"CONCLUIDO: {total} na fila, {added} adicionadas agora.")
