# -*- coding: utf-8 -*-
"""
SINCRONIZADOR GLOBAL DE PÁGINAS - querorango.com
Atualiza automaticamente TODAS as prateleiras da Home (index.html),
todas as 22 páginas de categoria (/receitas/<cat>/index.html) e a Busca (/busca/index.html)
sempre com as receitas mais recentes publicadas no site.
"""
import os
import re
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CAT_LABELS = {
    "air-fryer": "Air Fryer",
    "almoco": "Almoço & Jantar",
    "bolos": "Bolos & Tortas",
    "boteco": "Comida de Boteco",
    "cafe-da-manha": "Café da Manhã",
    "carne-moida": "Carne Moída",
    "economicas": "Econômicas",
    "frango": "Frango",
    "lanches": "Lanches & Petiscos",
    "marmitas": "Marmitas & Meal Prep",
    "massas": "Massas & Risotos",
    "paes": "Pães & Padaria",
    "peixes": "Peixes & Frutos do Mar",
    "pressao": "Panela de Pressão",
    "rapidas": "Rápidas",
    "regional": "Culinária Regional",
    "saudavel": "Saudável & Fit",
    "sem-gluten": "Sem Glúten",
    "sobremesas": "Doces & Sobremesas",
    "sopas": "Sopas & Caldos",
    "vegetarianas": "Vegetarianas",
    "virais": "Virais",
}

def extract_recipe_meta(html_path, cat_slug, slug):
    """Extrai metadados reais de uma página de receita HTML."""
    title = slug.replace("-", " ").title()
    img = "/assets/recipes/feijoada.jpg"
    desc = "Receita completa com ingredientes na medida e passo a passo prático."
    prep_time = "25 min"
    mtime = os.path.getmtime(html_path)

    try:
        with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
            head = f.read(6000)

        m_title = re.search(r'<title>(.*?)(?:\s*\|.*?)?</title>', head, re.S)
        if m_title:
            title = re.sub(r'\s+', ' ', m_title.group(1)).strip()

        m_img = re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', head)
        if m_img:
            img = m_img.group(1).replace("https://querorango.com", "")

        m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', head)
        if m_desc:
            desc = m_desc.group(1).strip()

        m_time = re.search(r'(\d+\s*min)', head)
        if m_time:
            prep_time = m_time.group(1)
    except Exception:
        pass

    return {
        "cat_slug": cat_slug,
        "cat_label": CAT_LABELS.get(cat_slug, cat_slug.replace("-", " ").title()),
        "slug": slug,
        "url": f"/receitas/{cat_slug}/{slug}/",
        "title": title,
        "img": img,
        "desc": desc[:130] + ("..." if len(desc) > 130 else ""),
        "prep_time": prep_time,
        "mtime": mtime,
    }

def scan_all_recipes():
    """Varre todas as receitas publicadas em receitas/<cat>/<slug>/index.html."""
    receitas_dir = os.path.join(BASE_DIR, "receitas")
    all_recipes = []
    by_cat = {}

    if not os.path.exists(receitas_dir):
        return all_recipes, by_cat

    for cat in sorted(os.listdir(receitas_dir)):
        cat_path = os.path.join(receitas_dir, cat)
        if not os.path.isdir(cat_path):
            continue
        by_cat[cat] = []
        for slug in os.listdir(cat_path):
            rec_file = os.path.join(cat_path, slug, "index.html")
            if os.path.isfile(rec_file):
                meta = extract_recipe_meta(rec_file, cat, slug)
                all_recipes.append(meta)
                by_cat[cat].append(meta)

        # Ordena cada categoria da mais recente para a mais antiga
        by_cat[cat].sort(key=lambda r: (r["mtime"], r["slug"]), reverse=True)

    # Ordena todas as receitas da mais recente para a mais antiga
    all_recipes.sort(key=lambda r: (r["mtime"], r["slug"]), reverse=True)
    return all_recipes, by_cat

def render_standard_card(r, badge_text=None):
    safe_title = r["title"].replace('"', '&quot;')
    safe_desc = r["desc"].replace('"', '&quot;')
    tag = badge_text or r["cat_label"]
    return f'''      <article class="card">
        <a href="{r['url']}">
          <img class="card-img" src="{r['img']}" alt="{safe_title}" loading="lazy" width="400" height="300">
        </a>
        <div class="card-body">
          <div class="card-meta">
            <span class="tag tag-primary">{tag}</span>
            <span>⏱ {r['prep_time']}</span>
          </div>
          <h3 class="card-title">
            <a href="{r['url']}">{r['title']}</a>
          </h3>
          <p class="card-desc">{safe_desc}</p>
          <div class="stars-meta">
            <span class="stars">⭐⭐⭐⭐⭐</span>
            <span>4.9</span>
          </div>
        </div>
      </article>'''

def render_boteco_card(r):
    safe_title = r["title"].replace('"', '&quot;')
    safe_desc = r["desc"].replace('"', '&quot;')
    return f'''      <article class="recipe-card">
        <a href="{r['url']}" class="recipe-card-img-wrap">
          <img src="{r['img']}" alt="{safe_title}" loading="lazy" width="400" height="250" style="width:100%;height:210px;object-fit:cover;">
          <span class="recipe-badge">🍺 Boteco</span>
        </a>
        <div class="recipe-card-body">
          <div class="recipe-card-meta">
            <span>⏱️ {r['prep_time']}</span>
            <span>🔥 Petisco</span>
          </div>
          <h3 class="recipe-card-title">
            <a href="{r['url']}">{r['title']}</a>
          </h3>
          <p class="recipe-card-desc">{safe_desc}</p>
        </div>
      </article>'''

def replace_shelf_grid(html, comment_marker, new_cards_html):
    """Substitui o conteúdo da <div class="grid-..."> imediatamente após o comentário marcador.
    Suporta marcadores de comentário HTML e também busca direta por div class=grid-.
    """
    # Encontrar posição do marcador (comentário HTML ou string direta)
    idx = html.find(comment_marker)
    if idx < 0:
        return html
    # Procurar o próximo <div class="grid- após o marcador (ignora quebras de linha no atributo)
    grid_start = html.find('<div class="grid-', idx)
    if grid_start < 0:
        # Tentar também grid sem aspas duplas ou com espaço
        grid_start = html.find("<div class='grid-", idx)
    if grid_start < 0:
        return html
    # Encontra o fim da tag de abertura (pode ter quebras de linha antes do >)
    open_end = html.find('>', grid_start) + 1
    if open_end <= 0:
        return html

    # Encontra o </div> que fecha este grid contando profundidade de <div>
    pos = open_end
    depth = 1
    while depth > 0 and pos < len(html):
        next_open = html.find('<div', pos)
        next_close = html.find('</div>', pos)
        if next_close < 0:
            break
        if next_open != -1 and next_open < next_close:
            depth += 1
            pos = next_open + 4
        else:
            depth -= 1
            if depth == 0:
                return html[:open_end] + "\n" + new_cards_html + "\n    " + html[next_close:]
            pos = next_close + 6
    return html

def select_diverse_recipes(recipes, qty, global_used=None):
    """Seleciona até `qty` receitas garantindo que nenhuma foto se repita na prateleira nem na Home inteira."""
    selected = []
    used_imgs = global_used if global_used is not None else set()
    local_used = set()
    leftovers = []
    for r in recipes:
        if r["img"] not in used_imgs and r["img"] not in local_used:
            selected.append(r)
            used_imgs.add(r["img"])
            local_used.add(r["img"])
            if len(selected) >= qty:
                return selected
        else:
            leftovers.append(r)
    for r in leftovers:
        if len(selected) >= qty:
            break
        if r["img"] not in local_used:
            selected.append(r)
            local_used.add(r["img"])
    for r in leftovers:
        if len(selected) >= qty:
            break
        if r not in selected:
            selected.append(r)
    return selected


def sync_home(all_recipes, by_cat):
    home_file = os.path.join(BASE_DIR, "index.html")
    if not os.path.exists(home_file):
        return False

    with open(home_file, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()

    total_count = len(all_recipes)
    today_br = datetime.now().strftime("%d/%m/%Y")

    # 1. Atualizar contadores globais na Home ("Todas as Receitas (XXX+)" e Boteco)
    html = re.sub(
        r'Todas as Receitas \(\d+\+?\)',
        f'Todas as Receitas ({total_count})',
        html
    )
    boteco_count = len(by_cat.get("boteco", []))
    if boteco_count > 0:
        html = re.sub(
            r'Ver Todas as \d+ Receitas →',
            f'Ver Todas as {boteco_count} Receitas →',
            html
        )

    global_home_imgs = set()

    # 2. Atualizar Últimas Receitas Publicadas (8 mais recentes com fotos únicas na Home)
    latest_cards = "\n".join(render_standard_card(r, f"🆕 {today_br}") for r in select_diverse_recipes(all_recipes, 8, global_home_imgs))
    latest_block = f'''<!-- LATEST_RECIPES_START -->
    <div class="section-header mt-4">
      <div>
        <span class="tag tag-primary">Atualizado Hoje ({today_br})</span>
        <h2 class="section-title mt-1">Últimas Receitas Publicadas</h2>
        <p class="section-subtitle">Novas receitas adicionadas automaticamente todos os dias ao nosso catálogo ({total_count} receitas no ar)</p>
      </div>
      <a href="/receitas/" class="section-link">Explorar catálogo completo →</a>
    </div>

    <div class="grid-4">
{latest_cards}
    </div>
<!-- LATEST_RECIPES_END -->'''

    if "<!-- LATEST_RECIPES_START -->" in html and "<!-- LATEST_RECIPES_END -->" in html:
        html = re.sub(
            r'<!-- LATEST_RECIPES_START -->.*?<!-- LATEST_RECIPES_END -->',
            latest_block,
            html,
            flags=re.S
        )

    # 3. Atualizar Vitrine Especial: Comida de Boteco (6 receitas com fotos únicas na Home)
    boteco_list = by_cat.get("boteco", [])
    if boteco_list:
        boteco_cards = "\n".join(render_boteco_card(r) for r in select_diverse_recipes(boteco_list, 6, global_home_imgs))
        html = replace_shelf_grid(html, "<!-- Vitrine Especial: Comida de Boteco (300 Receitas) -->", boteco_cards)

    # 4. Atualizar Prateleiras 1 a 5 com as receitas mais recentes de cada categoria (sem repetir fotos na Home)
    shelves = [
        ("<!-- Prateleira 1: Em Alta na Air Fryer -->", "air-fryer", 4),
        ("<!-- Prateleira 2: Sem Tempo? Rápidas em 15 Minutos -->", "rapidas", 4),
        ("<!-- Prateleira 3: Café da Tarde & Bolos Fofinhos -->", "bolos", 4),
        ("<!-- Prateleira 4: Marmitas & Meal Prep para a Semana -->", "marmitas", 4),
        ("<!-- Prateleira 5: Sobremesas & Doces Irresistíveis -->", "sobremesas", 4),
    ]
    for marker, cat_slug, qty in shelves:
        cat_list = by_cat.get(cat_slug, [])
        if cat_list:
            cards = "\n".join(render_standard_card(r) for r in select_diverse_recipes(cat_list, qty, global_home_imgs))
            html = replace_shelf_grid(html, marker, cards)

    with open(home_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[SYNC HOME] index.html atualizada (Total: {total_count} receitas | Boteco: {boteco_count})")
    return True

def replace_grid_direct(html, new_cards_html):
    """Substitui o conteúdo da primeira <div class="grid-..."> encontrada na página."""
    grid_start = html.find('<div class="grid-')
    if grid_start < 0:
        grid_start = html.find("<div class='grid-")
    if grid_start < 0:
        return html
    # Fim da tag de abertura (suporta atributos extras e quebras de linha)
    open_end = html.find('>', grid_start) + 1
    if open_end <= 0:
        return html

    # Encontra o </div> que fecha este grid contando profundidade de <div>
    pos = open_end
    depth = 1
    while depth > 0 and pos < len(html):
        next_open = html.find('<div', pos)
        next_close = html.find('</div>', pos)
        if next_close < 0:
            break
        if next_open != -1 and next_open < next_close:
            depth += 1
            pos = next_open + 4
        else:
            depth -= 1
            if depth == 0:
                return html[:open_end] + "\n" + new_cards_html + "\n    " + html[next_close:]
            pos = next_close + 6
    return html


def sync_category_pages(by_cat):
    updated = 0
    for cat_slug, recipes in by_cat.items():
        cat_index = os.path.join(BASE_DIR, "receitas", cat_slug, "index.html")
        if not os.path.exists(cat_index) or not recipes:
            continue
        with open(cat_index, "r", encoding="utf-8", errors="ignore") as f:
            html = f.read()

        # Renderiza até 60 receitas mais recentes da categoria
        cards = "\n".join(render_standard_card(r) for r in recipes[:60])
        new_html = replace_grid_direct(html, cards)

        if new_html != html:
            with open(cat_index, "w", encoding="utf-8") as f:
                f.write(new_html)
            updated += 1

    print(f"[SYNC CATEGORIAS] {updated} páginas de categoria atualizadas")
    return updated

def sync_search_page(all_recipes):
    busca_file = os.path.join(BASE_DIR, "busca", "index.html")
    if not os.path.exists(busca_file):
        return False

    with open(busca_file, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()

    # Gera cards de busca com data-keywords (150 mais recentes para manter a página leve e rápida)
    items_html = []
    for r in all_recipes[:150]:
        safe_title = r["title"].replace('"', '&quot;')
        safe_desc = r["desc"].replace('"', '&quot;')
        kw = f"{r['title']} {r['cat_label']} {r['cat_slug']}".lower().replace('"', '')
        items_html.append(f'''      <article class="card recipe-search-item" data-keywords="{kw}">
        <a href="{r['url']}">
          <img class="card-img" src="{r['img']}" alt="{safe_title}" loading="lazy" width="400" height="300">
        </a>
        <div class="card-body">
          <div class="card-meta">
            <span class="tag tag-primary">{r['cat_label']}</span>
            <span>⏱ {r['prep_time']}</span>
          </div>
          <h3 class="card-title">
            <a href="{r['url']}">{r['title']}</a>
          </h3>
          <p class="card-desc">{safe_desc}</p>
        </div>
      </article>''')

    html = re.sub(
        r'Mostrando todas as \d+ receitas:',
        f'Mostrando as {min(len(all_recipes), 150)} receitas mais recentes (total: {len(all_recipes)}):',
        html
    )
    # Também corrigir variantes do texto
    html = re.sub(
        r'Mostrando as \d+ receitas mais recentes \(total: \d+\):',
        f'Mostrando as {min(len(all_recipes), 150)} receitas mais recentes (total: {len(all_recipes)}):',
        html
    )
    new_html = replace_grid_direct(html, "\n".join(items_html))
    if new_html != html:
        with open(busca_file, "w", encoding="utf-8") as f:
            f.write(new_html)
        print(f"[SYNC BUSCA] busca/index.html atualizada com {min(len(all_recipes), 150)} receitas")
        return True
    return False

def sync_all():
    all_recipes, by_cat = scan_all_recipes()
    sync_home(all_recipes, by_cat)
    sync_category_pages(by_cat)
    sync_search_page(all_recipes)
    return len(all_recipes)

if __name__ == "__main__":
    total = sync_all()
    print(f"SINCRONIZACAO COMPLETA: {total} receitas indexadas em todas as páginas.")
