# -*- coding: utf-8 -*-
import os, sys, json, re, time, traceback, logging, subprocess, requests
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# Auto-carregar .env se existir localmente
try:
    dotenv_path = os.path.join(BASE_DIR, ".env")
    if os.path.exists(dotenv_path):
        with open(dotenv_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    if k.strip() not in os.environ:
                        os.environ[k.strip()] = v.strip()
except Exception:
    pass

from build_catalog import build_article_text
from generator import save_recipe
from image_matcher import match_recipe_image
try:
    from pexels_fetcher import PexelsPool
    _PEXELS_POOL = PexelsPool()
except Exception:
    _PEXELS_POOL = None

QUEUE_FILE     = os.path.join(BASE_DIR, "recipe_queue.json")
PROGRESS_FILE  = os.path.join(BASE_DIR, "schedule_progress.json")
SITEMAP_FILE   = os.path.join(BASE_DIR, "sitemap.xml")
LOG_FILE       = os.path.join(BASE_DIR, "scheduler.log")

# 100 receitas por dia (em lote único diário) até 100.000 receitas
RECIPES_PER_BATCH = 100
GOAL = 100000

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
log = logging.getLogger("querorango")

# Credenciais Cloudflare
CF_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
CF_ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "75e47d7a5b78e2531cf4600007acd047")
CF_ZONE_ID = "b4fb41f79a12a97deb3a83cd0764d69d"

# Credenciais Buffer (Facebook)
BUFFER_TOKEN = "_dycXWygKpeBamrEhHYC-NOMZN4NbG_8I4kGWrIn-E2"
BUFFER_CHANNEL_ID = "6a9cb071065799be4698d386"

def deploy_to_cloudflare():
    """Deploy via Wrangler no Cloudflare Pages"""
    try:
        env = os.environ.copy()
        env["CLOUDFLARE_API_TOKEN"] = CF_TOKEN
        env["CLOUDFLARE_ACCOUNT_ID"] = CF_ACCOUNT_ID
        cmd = ["npx.cmd" if os.name == "nt" else "npx", "wrangler", "pages", "deploy", ".", "--project-name=querorango", "--branch=main", "--commit-dirty=true"]
        res = subprocess.run(cmd, cwd=BASE_DIR, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        if res.returncode == 0:
            log.info("[CLOUDFLARE] Deploy realizado com sucesso no Cloudflare Pages!")
            return True
        else:
            log.error("[CLOUDFLARE ERRO] Deploy falhou: " + str(res.stderr[:300]))
            return False
    except Exception as e:
        log.error("[CLOUDFLARE EXCECAO] " + str(e))
        return False

def purge_cf_cache():
    """Limpa o cache do Cloudflare para URLs novas responderem na hora"""
    try:
        url = f"https://api.cloudflare.com/client/v4/zones/{CF_ZONE_ID}/purge_cache"
        req = requests.post(url, json={"purge_everything": True}, headers={"Authorization": f"Bearer {CF_TOKEN}"}, timeout=15)
        log.info(f"[CLOUDFLARE CACHE] Purge realizado: {req.json().get('success')}")
    except Exception as e:
        log.warning(f"[CLOUDFLARE CACHE] Aviso: {e}")

def verify_live_url(url, retries=4, delay=5):
    """
    TRAVA ANTI-404: Verifica se a URL responde 200 OK no ar antes de postar no Facebook!
    Se responder 404, aguarda propagação da CDN ou aborta.
    """
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) QueroRangoHealthChecker/1.0"}
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                log.info(f"[VERIFICACAO AO VIVO] {url} -> 200 OK (Tentativa {attempt})")
                return True
            else:
                log.warning(f"[VERIFICACAO AO VIVO] {url} -> Status {r.status_code} (Tentativa {attempt})")
        except Exception as e:
            log.warning(f"[VERIFICACAO AO VIVO] {url} -> Erro: {e} (Tentativa {attempt})")
        if attempt < retries:
            time.sleep(delay)
    return False

def post_to_facebook(title, url, image_url=None, cat_name=None):
    """Publica na fanpage Comida Que Prende com link preview oficial e hashtags"""
    try:
        mutation = {
            "query": """
                mutation CreatePost($input: CreatePostInput!) {
                    createPost(input: $input) {
                        __typename
                        ... on PostActionSuccess {
                            post { id status }
                        }
                        ... on RestProxyError { message }
                        ... on LimitReachedError { message }
                        ... on InvalidInputError { message }
                    }
                }
            """,
            "variables": {
                "input": {
                    "channelId": BUFFER_CHANNEL_ID,
                    "text": f"🔥 Receita Nova no Quero Rango: {title}!\n\nConfira o passo a passo completo, ingredientes e modo de preparo no site:\n👉 {url}\n\n#receitas #gastronomia #comidacaseira #querorango #culinaria",
                    "mode": "shareNow",
                    "schedulingType": "automatic",
                    "metadata": {
                        "facebook": {
                            "type": "post",
                            "linkAttachment": { "url": url }
                        }
                    }
                }
            }
        }
        headers = {
            "Authorization": f"Bearer {BUFFER_TOKEN}",
            "Content-Type": "application/json"
        }
        res = requests.post("https://api.buffer.com", json=mutation, headers=headers, timeout=25)
        data = res.json().get("data", {}).get("createPost", {})
        if data.get("__typename") == "PostActionSuccess":
            pid = data.get("post", {}).get("id")
            log.info(f"[FACEBOOK OK] Publicado com sucesso na Fanpage Comida Que Prende! ID: {pid}")
            return True
        else:
            log.warning(f"[FACEBOOK AVISO] Resposta Buffer: {data}")
            return False
    except Exception as e:
        log.error(f"[FACEBOOK ERRO] {e}")
        return False

def update_sitemap(new_urls):
    if not os.path.exists(SITEMAP_FILE):
        return
    try:
        with open(SITEMAP_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        today = datetime.now().strftime("%Y-%m-%d")
        entries = []
        for url in new_urls:
            if url not in content:
                entries.append(
                    "  <url>\n    <loc>" + url + "</loc>\n    <lastmod>" + today + "</lastmod>\n"
                    + "    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>"
                )
        if entries:
            updated = content.replace("</urlset>", "\n".join(entries) + "\n</urlset>")
            with open(SITEMAP_FILE, "w", encoding="utf-8") as f:
                f.write(updated)
            log.info(f"[SITEMAP] +{len(entries)} URLs adicionadas")
    except Exception as e:
        log.error(f"[SITEMAP ERRO] {e}")

def update_rss():
    try:
        import generate_rss
        n = generate_rss.build_rss()
        log.info(f"[RSS] feed.rss atualizado com {n} receitas")
    except Exception as e:
        log.error(f"[RSS ERRO] {e}")

def update_home_latest_recipes(latest_items=None):
    """Atualiza a seção 'Receitas Recém-Publicadas' na Home (index.html) com as últimas receitas."""
    home_file = os.path.join(BASE_DIR, "index.html")
    if not os.path.exists(home_file):
        return
    try:
        with open(home_file, "r", encoding="utf-8", errors="ignore") as f:
            html = f.read()

        # Se não vierem itens da execução atual, pega os últimos publicados de schedule_progress.json
        cards_data = []
        if latest_items:
            for title, url, img, cat in latest_items[:8]:
                rel_url = url.replace("https://querorango.com", "")
                cards_data.append((title, rel_url, img, cat))
        else:
            prog = load_progress()
            batches = prog.get("published_batches", [])
            for b in reversed(batches):
                for u in b.get("urls", []):
                    rel_url = u.replace("https://querorango.com", "")
                    parts = [p for p in rel_url.split("/") if p]
                    cat = parts[1] if len(parts) >= 3 else "receitas"
                    slug = parts[2] if len(parts) >= 3 else "receita"
                    title = slug.replace("-", " ").title()
                    rec_html = os.path.join(BASE_DIR, "receitas", cat, slug, "index.html")
                    img = "/assets/recipes/feijoada.jpg"
                    if os.path.exists(rec_html):
                        with open(rec_html, "r", encoding="utf-8", errors="ignore") as rf:
                            rtxt = rf.read(4000)
                        m_t = re.search(r'<title>(.*?)(?:\s*\|.*?)?</title>', rtxt)
                        if m_t:
                            title = m_t.group(1).strip()
                        m_i = re.search(r'<meta property="og:image" content="([^"]+)"', rtxt)
                        if m_i:
                            img = m_i.group(1).replace("https://querorango.com", "")
                    cards_data.append((title, rel_url, img, cat))
                    if len(cards_data) >= 8:
                        break
                if len(cards_data) >= 8:
                    break

        if not cards_data:
            return

        today_br = datetime.now().strftime("%d/%m/%Y")
        cards_html = []
        for title, rel_url, img, cat in cards_data:
            cat_label = cat.replace("-", " ").title()
            safe_title = title.replace('"', '&quot;')
            cards_html.append(f'''      <article class="card">
        <a href="{rel_url}">
          <img class="card-img" src="{img}" alt="{safe_title}" loading="lazy" width="400" height="300">
        </a>
        <div class="card-body">
          <div class="card-meta">
            <span class="tag tag-primary">{cat_label}</span>
            <span>🆕 {today_br}</span>
          </div>
          <h3 class="card-title">
            <a href="{rel_url}">{title}</a>
          </h3>
          <p class="card-desc">Receita nova publicada hoje no Quero Rango com passo a passo completo.</p>
          <div class="stars-meta">
            <span class="stars">⭐⭐⭐⭐⭐</span>
            <span>4.9 (Nova)</span>
          </div>
        </div>
      </article>''')

        section_block = f'''<!-- LATEST_RECIPES_START -->
    <div class="section-header mt-4">
      <div>
        <span class="tag tag-primary">Atualizado Hoje ({today_br})</span>
        <h2 class="section-title mt-1">Últimas Receitas Publicadas</h2>
        <p class="section-subtitle">Novas receitas adicionadas automaticamente todos os dias ao nosso catálogo</p>
      </div>
      <a href="/receitas/" class="section-link">Explorar catálogo completo →</a>
    </div>

    <div class="grid-4">
{chr(10).join(cards_html)}
    </div>
<!-- LATEST_RECIPES_END -->'''

        if "<!-- LATEST_RECIPES_START -->" in html and "<!-- LATEST_RECIPES_END -->" in html:
            html = re.sub(
                r'<!-- LATEST_RECIPES_START -->.*?<!-- LATEST_RECIPES_END -->',
                section_block,
                html,
                flags=re.S
            )
        elif "<!-- Prateleira 1: Em Alta na Air Fryer -->" in html:
            html = html.replace(
                "<!-- Prateleira 1: Em Alta na Air Fryer -->",
                section_block + "\n\n    <!-- Prateleira 1: Em Alta na Air Fryer -->",
                1
            )

        with open(home_file, "w", encoding="utf-8") as f:
            f.write(html)
        log.info(f"[HOME] index.html atualizada com {len(cards_data)} receitas recentes!")
    except Exception as e:
        log.error(f"[HOME ERRO] {e}")

def load_queue():
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_queue(queue):
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"current_total": 633, "goal": GOAL, "batch_size": RECIPES_PER_BATCH, "published_batches": [], "last_run": None}

def save_progress(data):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def clean_title(title):
    """Limpa sufixos sintéticos feios como 'Versão Especial 16' ou 'Especial com Toque do Chef'"""
    t = re.sub(r'\s*Vers[aã]o\s+Especial\s*\d*', '', title, flags=re.I)
    t = re.sub(r'\s*Especial\s+com\s+Toque\s+do\s+Chef', '', t, flags=re.I)
    t = re.sub(r'\s*Tradicional\s+da\s+Vov[oó]', '', t, flags=re.I)
    t = re.sub(r'\s*Caseiro\s+Cl[aá]ssico', '', t, flags=re.I)
    return t.strip()

def build_recipe_object(item):
    cat_slug  = item["category_slug"]
    raw_title = item["title"]
    title     = clean_title(raw_title)
    slug      = item["slug"]
    main_ing  = item.get("main_ingredient", "ingrediente selecionado")
    sec_ing   = item.get("secondary_ingredient", "temperos especiais")
    cook_t    = item.get("cook_time", "25 min")
    prep_t    = item.get("prep_time", "15 min")
    image_url = item.get("image_url", "")
    if not image_url or "pexels.com" not in image_url:
        if _PEXELS_POOL is not None:
            image_url = _PEXELS_POOL.get_unique_photo(title, cat_slug)
        if not image_url:
            image_url = match_recipe_image(title, cat_slug, main_ing)

    try:
        cook_mins = int(re.search(r'\d+', cook_t).group())
    except Exception:
        cook_mins = 25
    try:
        prep_mins = int(re.search(r'\d+', prep_t).group())
    except Exception:
        prep_mins = 15
    total_mins = cook_mins + prep_mins

    article_html = build_article_text(title, cat_slug, main_ing, sec_ing)

    # Lógica Culinária Real por Categoria
    if cat_slug in ["bolos", "sobremesas", "virais"]:
        ingredients = [
            {"amount": "3", "unit": "unidades", "name": "de ovos grandes"},
            {"amount": "2", "unit": "xícaras", "name": "de farinha de trigo peneirada"},
            {"amount": "1 e 1/2", "unit": "xícara", "name": "de açúcar cristal ou refinado"},
            {"amount": "1/2", "unit": "xícara", "name": "de " + sec_ing},
            {"amount": "1", "unit": "porção especial", "name": "de " + main_ing},
            {"amount": "1", "unit": "colher de sopa", "name": "de fermento químico em pó"}
        ]
        steps = [
            {"text": "Bata os ovos com o açúcar por 3 minutos até formar um creme fofo e claro.", "timer_minutes": 3, "timer_label": "Bater Ovos"},
            {"text": "Acrescente a farinha peneirada alternando com " + sec_ing + " e misture suavemente.", "timer_minutes": 0},
            {"text": "Incorpore " + main_ing + " delicadamente e finalize com o fermento em pó.", "timer_minutes": 0},
            {"text": "Despeje na forma untada e asse a 180°C por cerca de " + str(cook_mins) + " minutos até passar no teste do palito.", "timer_minutes": cook_mins, "timer_label": "Forno a 180°C"},
            {"text": "Deixe amornar por 10 minutos antes de desenformar e servir.", "timer_minutes": 10, "timer_label": "Amornar"}
        ]
    elif cat_slug in ["sopas", "pressao"]:
        ingredients = [
            {"amount": "600", "unit": "g", "name": "de " + main_ing + " em pedaços"},
            {"amount": "2", "unit": "unidades", "name": "de " + sec_ing + " picadinhas"},
            {"amount": "3", "unit": "dentes", "name": "de alho amassados"},
            {"amount": "1", "unit": "unidade", "name": "de cebola grande picada"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal e pimenta-do-reino moída"},
            {"amount": "1,5", "unit": "litro", "name": "de água fervente ou caldo aromático"}
        ]
        steps = [
            {"text": "Aqueça o azeite na panela e doure o alho e a cebola por 3 minutos.", "timer_minutes": 3, "timer_label": "Refogar"},
            {"text": "Junte " + main_ing + " e doure bem para concentrar todos os sabores.", "timer_minutes": 5, "timer_label": "Dourar"},
            {"text": "Adicione " + sec_ing + " e cubra com o caldo fervente temperado com sal e pimenta.", "timer_minutes": 0},
            {"text": "Tampe e cozinhe por " + str(cook_mins) + " minutos até os ingredientes ficarem macios e aveludados.", "timer_minutes": cook_mins, "timer_label": "Cozimento"},
            {"text": "Finalize com cheiro-verde fresco e sirva bem fumegante.", "timer_minutes": 0}
        ]
    else:
        # Pratos Salgados, Carnes, Aves, Peixes, Air Fryer, Massas
        ingredients = [
            {"amount": "600", "unit": "g", "name": "de " + main_ing + " selecionados"},
            {"amount": "2", "unit": "colheres", "name": "de " + sec_ing},
            {"amount": "3", "unit": "dentes", "name": "de alho picadinhos"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva extravirgem"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal marinho e ervas frescas a gosto"},
            {"amount": "1", "unit": "unidade", "name": "de limão espremido ou cheiro-verde"}
        ]
        steps = [
            {"text": "Higienize e corte " + main_ing + ". Marine com alho, sal, azeite e " + sec_ing + " por 15 minutos.", "timer_minutes": 15, "timer_label": "Marinada"},
            {"text": "Inicie o cozimento em fogo médio-alto selando os alimentos por 5 minutos.", "timer_minutes": 5, "timer_label": "Selar"},
            {"text": "Cozinhe ou asse por " + str(cook_mins) + " minutos até atingir o ponto dourado e suculento.", "timer_minutes": cook_mins, "timer_label": "Cozimento Principal"},
            {"text": "Deixe descansar por 3 minutos para redistribuir os sucos antes de servir.", "timer_minutes": 3, "timer_label": "Descanso"}
        ]

    return {
        "category_slug": cat_slug, "title": title, "slug": slug,
        "meta_description": f"Receita testada de {title}: passo a passo prático, ingredientes na medida e modo de preparo infalível.",
        "prep_time": prep_t, "cook_time": cook_t, "total_time": f"{total_mins} min",
        "prep_minutes": prep_mins, "cook_minutes": cook_mins, "total_minutes": total_mins,
        "base_portions": 4, "yield_portions": "4 porções generosas",
        "calories": "320 kcal", "rating": "4.9", "rating_count": "310",
        "image_url": image_url,
        "ingredients": ingredients,
        "steps": steps,
        "faq": [
            {"q": "Qual o segredo para o ponto perfeito?", "a": "Respeitar o tempo de pré-aquecimento e o descanso final antes de servir."},
            {"q": "Posso congelar as sobras?", "a": "Sim! Guarde em pote hermético no freezer por até 60 dias."}
        ],
        "article_html": article_html
    }

def publish_batch():
    """
    Publicação Contínua:
      1. Gera o HTML completo da receita
      2. Atualiza sitemap e RSS
      3. Faz deploy no Cloudflare Pages
      4. Limpa cache do CDN
      5. TRAVA ANTI-404: Testa HTTP 200 no ar
      6. SÓ posta no Facebook se a página estiver 100% no ar!
    """
    prog = load_progress()
    current_total = prog.get("current_total", 633)

    if current_total >= GOAL:
        log.info(f"[META ATINGIDA] Já existem {current_total}/{GOAL} receitas publicadas.")
        return 0, 0, []

    queue = load_queue()
    if len(queue) < RECIPES_PER_BATCH:
        try:
            import fill_queue
            fill_queue.build_queue(max(500, RECIPES_PER_BATCH * 3))
            queue = load_queue()
        except Exception as e:
            log.error(f"[FILL_QUEUE ERRO] {e}")

    if not queue:
        log.warning("[FILA VAZIA] Sem receitas na fila.")
        return 0, 0, []

    batch_size = min(RECIPES_PER_BATCH, GOAL - current_total, len(queue))

    log.info("=" * 60)
    log.info(f"LOTE DIÁRIO (100/dia) | Atual: {current_total}/{GOAL} | Publicando: {batch_size} | Fila: {len(queue)}")
    log.info("=" * 60)

    published_urls = []
    published_items = []
    to_publish = queue[:batch_size]
    remaining_queue = queue[batch_size:]

    for item in to_publish:
        try:
            recipe_obj = build_recipe_object(item)
            path, word_count = save_recipe(recipe_obj)
            url = f"https://querorango.com/receitas/{item['category_slug']}/{item['slug']}/"
            published_urls.append(url)
            published_items.append((recipe_obj["title"], url, recipe_obj["image_url"], item["category_slug"]))
            log.info(f"[GERADA COM SUCESSO] {item['category_slug']}/{item['slug']} | {word_count} palavras")
        except Exception as e:
            log.error(f"[ERRO GERACAO] {item.get('slug')}: {e}")
            log.error(traceback.format_exc())

    if not published_urls:
        log.error("[ABORTADO] Nenhuma receita foi gerada.")
        return 0, 0, []

    # 1. Atualizar Sitemap, RSS, Home, Todas as Categorias e Busca
    update_sitemap(published_urls)
    update_rss()
    try:
        import site_sync
        site_sync.sync_all()
        log.info("[SITE SYNC] Home, 22 categorias e Busca sincronizadas com sucesso!")
    except Exception as e:
        log.error(f"[SITE SYNC ERRO] {e}")
        update_home_latest_recipes(published_items)

    # 2. Deploy no Cloudflare Pages
    deploy_ok = deploy_to_cloudflare()
    if deploy_ok:
        purge_cf_cache()

    # 3. TRAVA ANTI-404: Testar e postar até 2 destaques do lote no Facebook (para não dar spam/bloqueio)
    fb_posted = 0
    for title, url, img, cat in published_items[:2]:
        is_live = verify_live_url(url, retries=4, delay=5)
        if is_live:
            log.info(f"[POSTANDO FACEBOOK] URL confirmada 200 OK no ar! Disparando: {title}")
            if post_to_facebook(title, url, img, cat):
                fb_posted += 1
        else:
            log.error(f"[SEGURANCA ATIVADA] {url} NÃO respondeu 200 OK. POST NO FACEBOOK CANCELADO para evitar erro 404 na Fanpage!")

    # 4. Salvar fila e progresso
    save_queue(remaining_queue)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prog["current_total"] = current_total + len(published_urls)
    prog["last_run"] = now_str
    prog["published_batches"].append({
        "timestamp": now_str, "count": len(published_urls),
        "new_total": prog["current_total"],
        "queue_remaining": len(remaining_queue), "urls": published_urls
    })
    save_progress(prog)
    log.info(f"[LOTE CONCLUIDO] Total agora: {prog['current_total']}/{GOAL} | Restam na fila: {len(remaining_queue)}")
    return len(published_urls), 0, published_urls

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--run-once"
    if mode == "--run-once":
        publish_batch()
    elif mode == "--status":
        prog = load_progress()
        print(f"Total Publicado: {prog.get('current_total')} | Ultima execucao: {prog.get('last_run')}")
    else:
        print("Uso: python hourly_scheduler.py [--run-once | --status]")
