# -*- coding: utf-8 -*-
"""
BUSCADOR DE FOTOS REAIS PEXELS - querorango.com
Mapeia títulos de receitas em português para queries culinárias precisas em inglês,
busca na API do Pexels (com cache local em pexels_cache.json) e atribui URLs ÚNICAS
sem repetir fotos entre receitas.
"""
import os
import re
import json
import unicodedata
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(BASE_DIR, "pexels_cache.json")

def _load_pexels_key():
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if key:
        return key
    env_path = os.path.join(BASE_DIR, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("PEXELS_API_KEY="):
                    return line.split("=", 1)[1].strip()
    return ""

def _norm(text):
    if not text:
        return ""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()

def _extract_primary(title):
    t = _norm(title)
    parts = re.split(r"\b(?:com|rechead[oa]s?|cobert[oa]s?|acompanhad[oa]s?|servid[oa]s?|para|sobre)\b", t, maxsplit=1)
    return parts[0].strip() if parts else t

# Mapeamento de pratos em PT -> query culinária em EN para Pexels
DISH_TO_EN_QUERY = [
    (["bolo", "cenoura"], "carrot cake chocolate frosting"),
    (["bolo", "chocolate"], "chocolate cake slice"),
    (["bolo", "limao"], "lemon cake"),
    (["bolo", "laranja"], "orange cake"),
    (["bolo", "banana"], "banana bread cake"),
    (["bolo", "maca"], "apple cake cinnamon"),
    (["bolo", "milho"], "cornmeal cake"),
    (["bolo", "fuba"], "cornmeal cake"),
    (["bolo", "coco"], "coconut cake"),
    (["bolo"], "homemade cake"),
    (["pudim"], "caramel flan pudding"),
    (["manjar"], "coconut pudding dessert"),
    (["quindim"], "egg custard dessert"),
    (["brigadeiro"], "chocolate truffles"),
    (["palha italiana"], "chocolate fudge brownie"),
    (["mousse", "chocolate"], "chocolate mousse"),
    (["mousse", "maracuja"], "passion fruit mousse"),
    (["mousse", "limao"], "lemon mousse"),
    (["torta", "limao"], "lemon meringue pie"),
    (["torta", "morango"], "strawberry tart"),
    (["torta"], "sweet pie tart"),
    (["banoffee"], "banana caramel pie"),
    (["pave"], "tiramisu layered dessert"),
    (["sorvete"], "homemade ice cream"),
    (["cookie"], "chocolate chip cookies"),
    (["brownie"], "chocolate brownie"),
    (["s'mores"], "chocolate marshmallow dessert"),
    (["smores"], "chocolate marshmallow dessert"),
    (["uva do amor"], "caramelized fruit dessert"),
    (["pao de queijo"], "brazilian cheese bread"),
    (["pao de alho"], "garlic bread"),
    (["focaccia"], "focaccia bread"),
    (["croissant"], "butter croissant"),
    (["brioche"], "brioche bread"),
    (["baguete"], "baguette bread"),
    (["pao"], "artisan bread loaf"),
    (["waffle"], "belgian waffles berries"),
    (["panqueca"], "pancakes syrup"),
    (["crepioca"], "crepe breakfast"),
    (["tapioca"], "stuffed crepe"),
    (["torrada"], "french toast"),
    (["misto quente"], "grilled cheese sandwich"),
    (["tostex"], "grilled cheese sandwich"),
    (["hamburguer"], "gourmet burger"),
    (["x-salada"], "cheeseburger"),
    (["sanduiche"], "club sandwich"),
    (["wrap"], "chicken wrap tortilla"),
    (["quesadilla"], "cheese quesadilla"),
    (["ovos"], "scrambled eggs toast"),
    (["frittata"], "egg frittata"),
    (["omelete"], "cheese omelet"),
    (["acai"], "acai smoothie bowl"),
    (["granola"], "yogurt granola bowl"),
    (["smoothie"], "fruit smoothie"),
    (["moqueca"], "fish stew coconut"),
    (["salmao"], "baked salmon herbs"),
    (["bacalhau"], "baked cod fish"),
    (["tilapia"], "grilled fish fillet"),
    (["robalo"], "grilled sea bass fish"),
    (["merluza"], "fried fish fillets"),
    (["sardinha"], "grilled sardines"),
    (["camarao"], "garlic shrimp"),
    (["vongole"], "clams white wine pasta"),
    (["ceviche"], "fresh ceviche"),
    (["polvo"], "grilled octopus"),
    (["lula"], "fried calamari"),
    (["peixe"], "grilled fish dish"),
    (["lasanha"], "baked lasagna"),
    (["carbonara"], "spaghetti carbonara"),
    (["fettuccine"], "fettuccine alfredo"),
    (["nhoque"], "potato gnocchi pasta"),
    (["ravioli"], "ravioli pasta"),
    (["canelone"], "cannelloni pasta"),
    (["risoto"], "creamy risotto"),
    (["espaguete"], "spaghetti pasta"),
    (["talharim"], "tagliatelle pasta"),
    (["macarrao"], "pasta tomato sauce"),
    (["caldo verde"], "green kale soup"),
    (["canja"], "chicken rice soup"),
    (["sopa", "cebola"], "french onion soup"),
    (["creme", "abobora"], "pumpkin soup"),
    (["creme", "couve-flor"], "cauliflower cream soup"),
    (["sopa"], "homemade vegetable soup"),
    (["caldo"], "hot soup bowl"),
    (["coxinha da asa"], "crispy chicken wings"),
    (["tulipa"], "crispy chicken wings"),
    (["coxinha"], "fried chicken croquette"),
    (["pastel"], "fried empanada"),
    (["esfiha"], "baked meat pastry"),
    (["empada"], "savory chicken pie"),
    (["quibe"], "kibbeh fried"),
    (["kafta"], "beef kebab skewer"),
    (["torresmo"], "crispy pork belly"),
    (["calabresa"], "sliced grilled sausage onions"),
    (["mandioca"], "fried cassava yuca"),
    (["dadinho"], "fried cheese cubes"),
    (["queijo coalho"], "grilled halloumi cheese"),
    (["bolinho"], "fried savory balls"),
    (["polenta"], "crispy fried polenta"),
    (["batata"], "crispy french fries"),
    (["feijoada"], "black bean stew pork"),
    (["strogonoff"], "beef stroganoff"),
    (["parmegiana"], "chicken parmigiana"),
    (["escondidinho"], "shepherds pie"),
    (["almondega"], "meatballs tomato sauce"),
    (["polpetone"], "stuffed meatloaf"),
    (["costela"], "braised beef ribs"),
    (["picanha"], "grilled steak"),
    (["file mignon"], "beef tenderloin steak"),
    (["alcatra"], "grilled beef steak"),
    (["fraldinha"], "flank steak grilled"),
    (["cupim"], "slow roasted beef"),
    (["ossobuco"], "braised beef shank"),
    (["carne"], "beef stew"),
    (["galinhada"], "chicken rice dish"),
    (["arroz"], "savory rice dish"),
    (["frango"], "roasted chicken"),
    (["salada"], "fresh green salad"),
    (["lentilha"], "lentil stew"),
    (["grao de bico"], "chickpea curry"),
    (["berinjela"], "stuffed eggplant"),
    (["abobrinha"], "roasted zucchini"),
    (["banana"], "caramelized fried plantain"),
]

CAT_TO_EN_QUERY = {
    "air-fryer": "crispy air fryer food",
    "almoco": "home cooked dinner meat",
    "bolos": "homemade cake slice",
    "boteco": "bar food appetizers tapas",
    "cafe-da-manha": "breakfast plate coffee",
    "carne-moida": "ground beef dish",
    "economicas": "simple home cooked meal",
    "frango": "roasted chicken dish",
    "lanches": "savory snack sandwich",
    "marmitas": "meal prep lunch bowl",
    "massas": "italian pasta dish",
    "paes": "fresh baked bread",
    "peixes": "grilled seafood fish",
    "pressao": "slow cooked beef stew",
    "rapidas": "quick skillet meal",
    "regional": "brazilian traditional food",
    "saudavel": "healthy salad bowl",
    "sem-gluten": "gluten free healthy meal",
    "sobremesas": "sweet dessert plate",
    "sopas": "warm soup bowl",
    "vegetarianas": "vegetarian roasted vegetables",
    "vegetariano": "vegetarian healthy dish",
    "virais": "gourmet dessert food",
}

def get_en_query(title, cat_slug=""):
    primary = _extract_primary(title)
    for kws, q in DISH_TO_EN_QUERY:
        if all(re.search(r"\b" + re.escape(_norm(k)), primary) for k in kws):
            return q
    full = _norm(title)
    for kws, q in DISH_TO_EN_QUERY:
        if all(re.search(r"\b" + re.escape(_norm(k)), full) for k in kws):
            return q
    return CAT_TO_EN_QUERY.get(cat_slug, "delicious homemade food")

class PexelsPool:
    def __init__(self):
        self.key = _load_pexels_key()
        self.cache = {}
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    self.cache = json.load(f)
            except Exception:
                self.cache = {}
        self.used_urls = set()

    def save_cache(self):
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)

    def fetch_query(self, query, per_page=80):
        if query in self.cache and self.cache[query]:
            return self.cache[query]
        if not self.key:
            return []
        try:
            r = requests.get(
                "https://api.pexels.com/v1/search",
                params={"query": query, "per_page": per_page, "orientation": "landscape"},
                headers={"Authorization": self.key},
                timeout=15,
            )
            if r.status_code == 200:
                photos = r.json().get("photos", [])
                urls = [
                    f"https://images.pexels.com/photos/{p['id']}/pexels-photo-{p['id']}.jpeg?auto=compress&cs=tinysrgb&w=800"
                    for p in photos
                ]
                self.cache[query] = urls
                return urls
        except Exception as e:
            print(f"[PEXELS WARN] {query}: {e}")
        return []

    def get_unique_photo(self, title, cat_slug=""):
        q = get_en_query(title, cat_slug)
        urls = self.fetch_query(q)
        for u in urls:
            if u not in self.used_urls:
                self.used_urls.add(u)
                return u
        # Fallback para query da categoria se a específica esgotar
        cat_q = CAT_TO_EN_QUERY.get(cat_slug, "delicious homemade food")
        if cat_q != q:
            for u in self.fetch_query(cat_q):
                if u not in self.used_urls:
                    self.used_urls.add(u)
                    return u
        # Último recurso: primeira da query específica (se 80+ da mesma query já foram usadas)
        return urls[0] if urls else ""

if __name__ == "__main__":
    pool = PexelsPool()
    for t, c in [
        ("Queijo Coalho Grelhado com Melado de Cana", "boteco"),
        ("Esfiha Fechada de Queijo Coalho", "boteco"),
        ("Feijoada Vegana de Banana-da-Terra", "vegetarianas"),
        ("Bolo de Nozes com Recheio de Paçoca", "bolos"),
        ("Quesadilla Rápida de Queijo e Milho", "rapidas"),
    ]:
        print(f"{t:45s} -> {pool.get_unique_photo(t, c)}")
    pool.save_cache()
