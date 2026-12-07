# -*- coding: utf-8 -*-
"""
CORRETOR E SELETOR SEMÂNTICO DE IMAGENS - querorango.com
Mapeia qualquer receita (título + categoria + ingrediente) para uma foto REAL
e existente em /assets/recipes/ que faça sentido culinário com o prato.
"""
import os
import re
import unicodedata

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def _norm(text):
    if not text:
        return ""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()

# Regras ordenadas da mais específica para a mais genérica.
# Todas as imagens apontam para arquivos REAIS verificados em assets/recipes/.
KEYWORD_RULES = [
    # --- DOCES, BOLOS & SOBREMESAS ESPECÍFICOS ---
    (["bolo", "cenoura"], "/assets/recipes/bolo-cenoura.jpg"),
    (["bolo", "fuba"], "/assets/recipes/bolo-fuba.jpg"),
    (["bolo", "milho"], "/assets/recipes/bolo-milho.jpg"),
    (["bolo", "banana"], "/assets/recipes/bolo-banana.jpg"),
    (["bolo", "laranja"], "/assets/recipes/bolo-laranja.jpg"),
    (["bolo", "limao"], "/assets/recipes/bolo-limao.jpg"),
    (["bolo", "maca"], "/assets/recipes/bolo-maca.jpg"),
    (["bolo", "toalha felpuda"], "/assets/recipes/bolo-fuba.jpg"),
    (["bolo", "coco"], "/assets/recipes/bolo-fuba.jpg"),
    (["bolo", "chocolate"], "/assets/recipes/bolo-cenoura.jpg"),
    (["bolo", "iogurte"], "/assets/recipes/bolo-limao.jpg"),
    (["bolo", "mesclado"], "/assets/recipes/bolo-cenoura.jpg"),
    (["bolo", "caneca"], "/assets/recipes/bolo-cenoura.jpg"),
    (["bolo", "abacaxi"], "/assets/recipes/bolo-laranja.jpg"),
    (["bolo", "nozes"], "/assets/recipes/bolo-maca.jpg"),
    (["bolo", "cafe"], "/assets/recipes/bolo-maca.jpg"),
    (["bolo red velvet"], "/assets/recipes/torta-holandesa.jpg"),
    (["bolo de tapioca"], "/assets/recipes/bolo-fuba.jpg"),
    (["bolo"], "/assets/recipes/bolo-fuba.jpg"),
    (["sorvete"], "/assets/recipes/mousse-chocolate.jpg"),
    (["pudim"], "/assets/recipes/pudim.jpg"),
    (["manjar"], "/assets/recipes/pudim.jpg"),
    (["quindim"], "/assets/recipes/quindim.jpg"),
    (["brigadeiro"], "/assets/recipes/brigadeiro.jpg"),
    (["beijinho"], "/assets/recipes/doce-leite.jpg"),
    (["doce de leite"], "/assets/recipes/doce-leite.jpg"),
    (["cocada"], "/assets/recipes/doce-leite.jpg"),
    (["mousse", "chocolate"], "/assets/recipes/mousse-chocolate.jpg"),
    (["mousse", "maracuja"], "/assets/recipes/mousse-maracuja.jpg"),
    (["mousse", "limao"], "/assets/recipes/torta-limao.jpg"),
    (["torta", "limao"], "/assets/recipes/torta-limao.jpg"),
    (["torta", "holandesa"], "/assets/recipes/torta-holandesa.jpg"),
    (["torta", "bolacha"], "/assets/recipes/pave.jpg"),
    (["torta", "morango"], "/assets/recipes/torta-holandesa.jpg"),
    (["banoffee"], "/assets/recipes/banoffee.jpg"),
    (["chico balanceado"], "/assets/recipes/banoffee.jpg"),
    (["pave"], "/assets/recipes/pave.jpg"),
    (["arroz doce"], "/assets/recipes/arroz-doce.jpg"),
    (["gelatina"], "/assets/recipes/gelatina-mosaico.jpg"),
    (["cookie"], "/assets/recipes/cookie-ny.jpg"),
    (["brownie"], "/assets/recipes/mousse-chocolate.jpg"),
    (["s'mores"], "/assets/recipes/mousse-chocolate.jpg"),
    (["smores"], "/assets/recipes/mousse-chocolate.jpg"),
    (["chia"], "/assets/recipes/chia-pudding.jpg"),
    (["acai"], "/assets/recipes/chia-pudding.jpg"),
    (["rosca"], "/assets/recipes/rosca-doce.jpg"),
    (["papaia"], "/assets/recipes/mousse-maracuja.jpg"),
    (["creme", "confeiteiro"], "/assets/recipes/pudim.jpg"),
    (["banana assada"], "/assets/recipes/bolo-banana.jpg"),

    # --- PÃES & CAFÉ DA MANHÃ ---
    (["pao de queijo"], "/assets/recipes/pao-de-queijo.jpg"),
    (["pao de alho"], "/assets/recipes/pao-alho.jpg"),
    (["pao frances"], "/assets/recipes/pao-frances.jpg"),
    (["pao na chapa"], "/assets/recipes/pao-frances.jpg"),
    (["pao australiano"], "/assets/recipes/pao-integral.jpg"),
    (["pao", "centeio"], "/assets/recipes/pao-integral.jpg"),
    (["pao", "forma"], "/assets/recipes/pao-integral.jpg"),
    (["pao", "integral"], "/assets/recipes/pao-integral.jpg"),
    (["pao", "cebola"], "/assets/recipes/focaccia.jpg"),
    (["pao", "abobora"], "/assets/recipes/pao-frances.jpg"),
    (["pao sovado"], "/assets/recipes/pao-frances.jpg"),
    (["baguete"], "/assets/recipes/pao-frances.jpg"),
    (["ciabatta"], "/assets/recipes/focaccia.jpg"),
    (["focaccia"], "/assets/recipes/focaccia.jpg"),
    (["croissant"], "/assets/recipes/croissant.jpg"),
    (["brioche"], "/assets/recipes/croissant.jpg"),
    (["torrada francesa"], "/assets/recipes/french-toast.jpg"),
    (["french toast"], "/assets/recipes/french-toast.jpg"),
    (["rabanada"], "/assets/recipes/french-toast.jpg"),
    (["waffle"], "/assets/recipes/waffle.jpg"),
    (["panqueca"], "/assets/recipes/panqueca-americana.jpg"),
    (["crepioca"], "/assets/recipes/panqueca-americana.jpg"),
    (["crepe"], "/assets/recipes/panqueca-americana.jpg"),
    (["misto quente"], "/assets/recipes/misto-quente.jpg"),
    (["tostex"], "/assets/recipes/misto-quente.jpg"),
    (["queijo quente"], "/assets/recipes/misto-quente.jpg"),
    (["sanduiche", "pernil"], "/assets/recipes/sanduiche-pernil.jpg"),
    (["x-salada"], "/assets/recipes/hamburguer.jpg"),
    (["hamburguer"], "/assets/recipes/hamburguer.jpg"),
    (["sanduiche"], "/assets/recipes/misto-quente.jpg"),
    (["wrap"], "/assets/recipes/wrap-atum.jpg"),
    (["avocado"], "/assets/recipes/avocado-toast.jpg"),
    (["abacate"], "/assets/recipes/avocado-toast.jpg"),
    (["ovos benedict"], "/assets/recipes/avocado-toast.jpg"),
    (["ovos mexidos"], "/assets/recipes/avocado-toast.jpg"),
    (["frittata"], "/assets/recipes/avocado-toast.jpg"),
    (["omelete"], "/assets/recipes/avocado-toast.jpg"),
    (["granola"], "/assets/recipes/granola.jpg"),
    (["iogurte"], "/assets/recipes/granola.jpg"),
    (["smoothie"], "/assets/recipes/chia-pudding.jpg"),
    (["vitamina"], "/assets/recipes/chia-pudding.jpg"),

    # --- PEIXES & FRUTOS DO MAR ---
    (["moqueca"], "/assets/recipes/moqueca.jpg"),
    (["bobo de camarao"], "/assets/recipes/bobo-camarao.jpg"),
    (["camarao na moranga"], "/assets/recipes/camarao-moranga.jpg"),
    (["camarao"], "/assets/recipes/bobo-camarao.jpg"),
    (["ceviche"], "/assets/recipes/ceviche.jpg"),
    (["bolinho de bacalhau"], "/assets/recipes/bolinho-bacalhau.jpg"),
    (["bacalhau"], "/assets/recipes/peixe-assado.jpg"),
    (["iscas de tilapi"], "/assets/recipes/boteco/isca-tilapia.jpg"),
    (["isca", "tilapia"], "/assets/recipes/boteco/isca-tilapia.jpg"),
    (["iscas de merluza"], "/assets/recipes/iscas-peixe.jpg"),
    (["iscas de peixe"], "/assets/recipes/iscas-peixe.jpg"),
    (["salmao", "grelhad"], "/assets/recipes/peixe-grelhado.jpg"),
    (["salmao"], "/assets/recipes/peixe-assado.jpg"),
    (["robalo"], "/assets/recipes/peixe-grelhado.jpg"),
    (["tilapia"], "/assets/recipes/peixe-grelhado.jpg"),
    (["merluza"], "/assets/recipes/peixe-assado.jpg"),
    (["peixe dourado"], "/assets/recipes/peixe-assado.jpg"),
    (["posta de dourado"], "/assets/recipes/peixe-assado.jpg"),
    (["pintado"], "/assets/recipes/moqueca.jpg"),
    (["atum"], "/assets/recipes/wrap-atum.jpg"),
    (["lula"], "/assets/recipes/iscas-peixe.jpg"),
    (["polvo"], "/assets/recipes/peixe-grelhado.jpg"),
    (["vongole"], "/assets/recipes/ceviche.jpg"),
    (["marisco"], "/assets/recipes/moqueca.jpg"),
    (["peixe"], "/assets/recipes/peixe-assado.jpg"),

    # --- PRATOS PRINCIPAIS PRIORITÁRIOS (nunca podem ser sequestrados por temperos) ---
    (["feijoada"], "/assets/recipes/feijoada.jpg"),
    (["bobo"], "/assets/recipes/bobo-camarao.jpg"),
    (["pastel"], "/assets/recipes/pastel.jpg"),
    (["tulipa"], "/assets/recipes/frango-passarinho.jpg"),
    (["coxinha da asa"], "/assets/recipes/frango-passarinho.jpg"),
    (["coxinhas da asa"], "/assets/recipes/frango-passarinho.jpg"),

    # --- MASSAS & RISOTOS ---
    (["lasanha"], "/assets/recipes/lasanha.jpg"),
    (["carbonara"], "/assets/recipes/carbonara.jpg"),
    (["fettuccine"], "/assets/recipes/fettuccine-alfredo.jpg"),
    (["alfredo"], "/assets/recipes/fettuccine-alfredo.jpg"),
    (["mac and cheese"], "/assets/recipes/mac-and-cheese.jpg"),
    (["alho e oleo"], "/assets/recipes/macarrao-alho-oleo.jpg"),
    (["nhoque"], "/assets/recipes/nhoque.jpg"),
    (["canelone"], "/assets/recipes/canelone.jpg"),
    (["conchiglione"], "/assets/recipes/conchiglione.jpg"),
    (["ravioli"], "/assets/recipes/nhoque.jpg"),
    (["capeletti"], "/assets/recipes/sopa-capeletti.jpg"),
    (["risoto"], "/assets/recipes/risoto.jpg"),
    (["espaguete"], "/assets/recipes/carbonara.jpg"),
    (["talharim"], "/assets/recipes/fettuccine-alfredo.jpg"),
    (["penne"], "/assets/recipes/mac-and-cheese.jpg"),
    (["macarrao"], "/assets/recipes/macarrao-alho-oleo.jpg"),

    # --- SOPAS & CALDOS ---
    (["caldo verde"], "/assets/recipes/caldo-verde.jpg"),
    (["canja"], "/assets/recipes/canja.jpg"),
    (["sopa de cebola"], "/assets/recipes/sopa-cebola.jpg"),
    (["creme de abobora"], "/assets/recipes/creme-abobora.jpg"),
    (["caldo de abobora"], "/assets/recipes/creme-abobora.jpg"),
    (["creme de milho"], "/assets/recipes/creme-milho.jpg"),
    (["creme de mandioquinha"], "/assets/recipes/creme-abobora.jpg"),
    (["creme de couve-flor"], "/assets/recipes/sopa-cebola.jpg"),
    (["tacaca"], "/assets/recipes/tacaca.jpg"),
    (["dobradinha"], "/assets/recipes/feijoada.jpg"),
    (["caldo de mocoto"], "/assets/recipes/caldo-verde.jpg"),
    (["minestrone"], "/assets/recipes/sopa-legumes.jpg"),
    (["sopa"], "/assets/recipes/sopa-legumes.jpg"),
    (["caldo"], "/assets/recipes/caldo-verde.jpg"),
    (["creme de"], "/assets/recipes/creme-abobora.jpg"),

    # --- SALGADOS, PETISCOS & BOTECO ---
    (["coxinha da asa"], "/assets/recipes/frango-passarinho.jpg"),
    (["coxinhas da asa"], "/assets/recipes/frango-passarinho.jpg"),
    (["coxinha"], "/assets/recipes/coxinha.jpg"),
    (["pastel"], "/assets/recipes/pastel.jpg"),
    (["empada"], "/assets/recipes/empada.jpg"),
    (["esfiha"], "/assets/recipes/esfiha.jpg"),
    (["croquete"], "/assets/recipes/croquete.jpg"),
    (["enroladinho"], "/assets/recipes/enroladinho-salsicha.jpg"),
    (["bolinho de arroz"], "/assets/recipes/bolinho-arroz.jpg"),
    (["bolinho de feijoada"], "/assets/recipes/boteco/bolinho-feijoada.jpg"),
    (["dadinho de tapioca"], "/assets/recipes/boteco/dadinho-tapioca.jpg"),
    (["dadinho de polenta"], "/assets/recipes/polenta.jpg"),
    (["torresmo"], "/assets/recipes/boteco/torresmo-rolo.jpg"),
    (["calabresa"], "/assets/recipes/boteco/calabresa-acebolada.jpg"),
    (["mandioca frita"], "/assets/recipes/boteco/mandioca-frita.jpg"),
    (["aipim frito"], "/assets/recipes/boteco/mandioca-frita.jpg"),
    (["quibe"], "/assets/recipes/quibe.jpg"),
    (["kafta"], "/assets/recipes/quibe.jpg"),
    (["acaraje"], "/assets/recipes/acaraje.jpg"),
    (["vinagrete"], "/assets/recipes/ceviche.jpg"),
    (["torta de frango"], "/assets/recipes/empada.jpg"),
    (["torta", "palmito"], "/assets/recipes/empada.jpg"),

    # --- CARNES BOVINAS & SUÍNAS ---
    (["feijoada"], "/assets/recipes/feijoada.jpg"),
    (["strogonoff", "carne"], "/assets/recipes/strogonoff.jpg"),
    (["strogonoff"], "/assets/recipes/strogonoff.jpg"),
    (["parmegiana"], "/assets/recipes/parmegiana.jpg"),
    (["escondidinho"], "/assets/recipes/escondidinho.jpg"),
    (["almondega"], "/assets/recipes/almondegas.jpg"),
    (["polpetone"], "/assets/recipes/almondegas.jpg"),
    (["rocambole"], "/assets/recipes/rocambole-carne.jpg"),
    (["bolo de carne"], "/assets/recipes/rocambole-carne.jpg"),
    (["rabada"], "/assets/recipes/rabada.jpg"),
    (["costela"], "/assets/recipes/costela.jpg"),
    (["chili"], "/assets/recipes/chili.jpg"),
    (["picadillo"], "/assets/recipes/carne-panela.jpg"),
    (["picadinho"], "/assets/recipes/carne-panela.jpg"),
    (["ossobuco"], "/assets/recipes/carne-panela.jpg"),
    (["carne de panela"], "/assets/recipes/carne-panela.jpg"),
    (["acem"], "/assets/recipes/carne-panela.jpg"),
    (["musculo"], "/assets/recipes/carne-panela.jpg"),
    (["vaca atolada"], "/assets/recipes/costela.jpg"),
    (["carne moida"], "/assets/recipes/carne-panela.jpg"),
    (["iscas de carne"], "/assets/recipes/carne-panela.jpg"),
    (["carne suina"], "/assets/recipes/costela.jpg"),
    (["file mignon"], "/assets/recipes/costela.jpg"),
    (["picanha"], "/assets/recipes/costela.jpg"),
    (["alcatra"], "/assets/recipes/costela.jpg"),
    (["fraldinha"], "/assets/recipes/costela.jpg"),
    (["maminha"], "/assets/recipes/costela.jpg"),
    (["contrafile"], "/assets/recipes/costela.jpg"),
    (["carne seca"], "/assets/recipes/escondidinho.jpg"),
    (["carne de sol"], "/assets/recipes/escondidinho.jpg"),

    # --- FRANGO ---
    (["frango xadrez"], "/assets/recipes/frango-xadrez.jpg"),
    (["frango a passarinho"], "/assets/recipes/frango-passarinho.jpg"),
    (["passarinho"], "/assets/recipes/frango-passarinho.jpg"),
    (["coxinha da asa"], "/assets/recipes/frango-passarinho.jpg"),
    (["tulipa"], "/assets/recipes/frango-passarinho.jpg"),
    (["peito de frango"], "/assets/recipes/peito-recheado.jpg"),
    (["rolinho de frango"], "/assets/recipes/peito-recheado.jpg"),
    (["salpicao"], "/assets/recipes/salpicao.jpg"),
    (["galinhada"], "/assets/recipes/arroz-carreteiro.jpg"),
    (["frango"], "/assets/recipes/peito-recheado.jpg"),

    # --- REGIONAIS, ARROZ, LEGUMES & VEGETARIANAS ---
    (["arroz carreteiro"], "/assets/recipes/arroz-carreteiro.jpg"),
    (["baiao de dois"], "/assets/recipes/baiao-de-dois.jpg"),
    (["feijao tropeiro"], "/assets/recipes/feijao-tropeiro.jpg"),
    (["cuscuz"], "/assets/recipes/cuscuz.jpg"),
    (["farofa"], "/assets/recipes/farofa.jpg"),
    (["polenta"], "/assets/recipes/polenta.jpg"),
    (["batata hasselback"], "/assets/recipes/hasselback.jpg"),
    (["batata doce"], "/assets/recipes/legumes-assados.jpg"),
    (["batata"], "/assets/recipes/hasselback.jpg"),
    (["berinjela"], "/assets/recipes/berinjela-recheada.jpg"),
    (["grao de bico"], "/assets/recipes/curry-grao-bico.jpg"),
    (["curry"], "/assets/recipes/curry-grao-bico.jpg"),
    (["falafel"], "/assets/recipes/falafel.jpg"),
    (["lentilha"], "/assets/recipes/curry-grao-bico.jpg"),
    (["pure de abobora"], "/assets/recipes/creme-abobora.jpg"),
    (["abobora"], "/assets/recipes/creme-abobora.jpg"),
    (["abobrinha"], "/assets/recipes/legumes-assados.jpg"),
    (["repolho"], "/assets/recipes/legumes-assados.jpg"),
    (["banana-da-terra"], "/assets/recipes/farofa.jpg"),
    (["banana da terra"], "/assets/recipes/farofa.jpg"),
    (["queijo coalho"], "/assets/recipes/boteco/dadinho-tapioca.jpg"),
    (["cogumelo"], "/assets/recipes/risoto.jpg"),
    (["shimeji"], "/assets/recipes/risoto.jpg"),
    (["arroz"], "/assets/recipes/arroz-carreteiro.jpg"),
    (["salada"], "/assets/recipes/legumes-assados.jpg"),
    (["quinoa"], "/assets/recipes/legumes-assados.jpg"),
]

# Fallbacks por categoria (apenas arquivos que EXISTEM em assets/recipes/)
CATEGORY_FALLBACKS = {
    "air-fryer": "/assets/recipes/frango-passarinho.jpg",
    "almoco": "/assets/recipes/carne-panela.jpg",
    "bolos": "/assets/recipes/bolo-cenoura.jpg",
    "boteco": "/assets/recipes/boteco/calabresa-acebolada.jpg",
    "cafe-da-manha": "/assets/recipes/panqueca-americana.jpg",
    "carne-moida": "/assets/recipes/almondegas.jpg",
    "economicas": "/assets/recipes/arroz-carreteiro.jpg",
    "frango": "/assets/recipes/peito-recheado.jpg",
    "lanches": "/assets/recipes/pastel.jpg",
    "marmitas": "/assets/recipes/escondidinho.jpg",
    "massas": "/assets/recipes/carbonara.jpg",
    "paes": "/assets/recipes/pao-frances.jpg",
    "peixes": "/assets/recipes/peixe-grelhado.jpg",
    "pressao": "/assets/recipes/carne-panela.jpg",
    "rapidas": "/assets/recipes/macarrao-alho-oleo.jpg",
    "regional": "/assets/recipes/baiao-de-dois.jpg",
    "saudavel": "/assets/recipes/legumes-assados.jpg",
    "sem-gluten": "/assets/recipes/pao-de-queijo.jpg",
    "sobremesas": "/assets/recipes/pudim.jpg",
    "sopas": "/assets/recipes/sopa-legumes.jpg",
    "vegetarianas": "/assets/recipes/berinjela-recheada.jpg",
    "virais": "/assets/recipes/cookie-ny.jpg",
}

def _verify_exists(rel_path):
    disk_path = os.path.join(BASE_DIR, rel_path.lstrip("/").replace("/", os.sep))
    return os.path.isfile(disk_path)

def _kw_in_text(kw, haystack):
    k = _norm(kw)
    # Usa borda de palavra no início (e no fim para palavras curtas como 'maca', 'atum', 'pao')
    if len(k) <= 5 and " " not in k:
        return re.search(r"\b" + re.escape(k) + r"\b", haystack) is not None
    return re.search(r"\b" + re.escape(k), haystack) is not None

def _extract_primary_dish(title):
    """Extrai a parte principal do título (antes de recheios, coberturas e acompanhamentos)."""
    t = _norm(title)
    parts = re.split(r"\b(?:com|rechead[oa]s?|cobert[oa]s?|acompanhad[oa]s?|servid[oa]s?|para|sobre)\b", t, maxsplit=1)
    return parts[0].strip() if parts else t

def match_recipe_image(title, cat_slug="", main_ingredient=""):
    """Retorna o caminho /assets/recipes/... mais fiel ao prato principal, garantido que existe no disco."""
    primary = _extract_primary_dish(title)
    # 1. Prioridade máxima: casa o prato principal (antes de 'com', 'recheado', 'para', etc.)
    for keywords, img_path in KEYWORD_RULES:
        if all(_kw_in_text(kw, primary) for kw in keywords):
            if _verify_exists(img_path):
                return img_path

    # 2. Fallback: casa título completo + ingrediente principal
    haystack = _norm(f"{title} {main_ingredient}")
    for keywords, img_path in KEYWORD_RULES:
        if all(_kw_in_text(kw, haystack) for kw in keywords):
            if _verify_exists(img_path):
                return img_path

    fb = CATEGORY_FALLBACKS.get(cat_slug, "/assets/recipes/carne-panela.jpg")
    if _verify_exists(fb):
        return fb
    return "/assets/recipes/carne-panela.jpg"

if __name__ == "__main__":
    # Teste rápido com os exemplos reais que estavam errados
    tests = [
        ("Vôngole na Manteiga e Vinho Branco com Torradas de Alho", "boteco"),
        ("Vinagrete Tradicional de Boteco com Cebola, Tomate e Azeite", "boteco"),
        ("Tulipas de Frango Marinadas na Cerveja com Crosta Crocante", "boteco"),
        ("Creme de Couve-Flor com Gorgonzola Suave", "sopas"),
        ("Galinhada Goiana com Piqui e Guariroba", "regional"),
        ("Salmão Assado com Crosta de Ervas e Parmesão", "peixes"),
        ("Bolo de Carne Moída com Cobertura de Barbecue", "carne-moida"),
        ("Espaguete aos Frutos do Mar com Vinho Branco", "massas"),
        ("Almôndegas Recheadas com Queijo Prato", "air-fryer"),
        ("Purê de Abóbora Cabotiá com Gengibre", "marmitas"),
        ("Arroz de Couve com Lentilha e Alho Dourado", "marmitas"),
        ("Frango com Quiabo e Molho Rústico", "marmitas"),
        ("Banana Assada com Canela e Mel", "air-fryer"),
    ]
    for t, c in tests:
        print(f"{c:15s} | {t:55s} -> {match_recipe_image(t, c)}")
