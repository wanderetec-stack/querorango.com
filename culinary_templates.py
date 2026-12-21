# -*- coding: utf-8 -*-
"""
GERADOR CULINÁRIO COERENTE POR TIPO DE PRATO - querorango.com
Gera ingredientes, modo de preparo e FAQs específicos por tipo de receita,
evitando erros gramaticais ('de de', 'e e') e passos absurdos ('marinar esfiha').
"""
import re
import hashlib
import unicodedata

def _norm(text):
    if not text:
        return ""
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()

def clean_ing_phrase(text):
    if not text:
        return ""
    t = re.sub(r"\s+", " ", str(text)).strip()
    # Remove prefixos duplicados ("de de ", "e ", "com ")
    t = re.sub(r"^(?:de|e|com)\s+", "", t, flags=re.I)
    t = re.sub(r"^(?:de|e|com)\s+", "", t, flags=re.I)
    # Corrige duplicações internas
    t = re.sub(r"\bde\s+de\b", "de", t, flags=re.I)
    t = re.sub(r"\be\s+e\b", "e", t, flags=re.I)
    t = re.sub(r"\bazeite\s+e\s+azeite\b", "azeite", t, flags=re.I)
    return t.strip()

def _split_title_parts(title):
    """Extrai ingrediente/recheio secundário do título quando não vier explícito."""
    parts = re.split(r"\b(?:com|rechead[oa]s?\s+de|ao|na|no)\b", title, maxsplit=1, flags=re.I)
    if len(parts) > 1:
        return clean_ing_phrase(parts[0]), clean_ing_phrase(parts[1])
    return clean_ing_phrase(title), "temperos frescos a gosto"

def detect_archetype(title, cat_slug=""):
    t = _norm(title)
    if any(k in t for k in ["mousse", "pudim", "manjar", "quindim", "sorvete", "pave", "palha italiana", "brigadeiro", "banoffee", "torta holandesa", "torta gelada", "torta de morango", "torta de limao", "s'mores", "smores", "uva do amor", "gelatina", "doce de leite", "arroz doce"]):
        return "chilled_dessert"
    if any(k in t for k in ["bolo", "brownie", "cookie", "muffin", "rosca", "waffle", "panqueca"]) or cat_slug == "bolos":
        return "baked_cake"
    if any(k in t for k in ["esfiha", "pastel", "empada", "torta salgada", "torta de frango", "pao", "baguete", "focaccia", "croissant", "brioche", "quiche", "coxinha", "croquete", "bolinho", "enroladinho", "quibe"]) or cat_slug == "paes":
        return "bakery_savory"
    if any(k in t for k in ["escondidinho", "lasanha", "gratinad", "canelone", "conchiglione", "parmegiana"]):
        return "layered_baked"
    if any(k in t for k in ["risoto", "macarrao", "espaguete", "talharim", "tagliatelle", "fettuccine", "nhoque", "ravioli", "penne", "capeletti"]) or cat_slug == "massas":
        return "pasta_risotto"
    if any(k in t for k in ["salada", "wrap", "sanduiche", "tostex", "misto", "crepioca", "tapioca", "ovos", "frittata", "omelete", "vinagrete", "bruschetta", "avocado", "bowl", "smoothie", "vitamina"]):
        return "fresh_skillet"
    if any(k in t for k in ["sopa", "caldo", "creme de", "moqueca", "feijoada", "dobradinha", "bobo", "curry", "rabada", "vaca atolada"]) or cat_slug in ["sopas", "pressao"]:
        return "soup_stew"
    if cat_slug == "air-fryer" or any(k in t for k in ["air fryer", "polenta", "mandioca", "batata", "chips", "queijo coalho", "dadinho"]):
        return "airfryer_crispy"
    if any(k in t for k in ["peixe", "salmao", "tilapia", "bacalhau", "robalo", "merluza", "sardinha", "camarao", "lula", "polvo", "vongole", "ceviche"]) or cat_slug == "peixes":
        return "seafood"
    return "savory_meat"

def build_coherent_recipe_parts(title, cat_slug="", main_ing="", sec_ing="", cook_mins=25, slug=""):
    t_main, t_sec = _split_title_parts(title)
    main = clean_ing_phrase(main_ing) if main_ing and len(main_ing) > 2 else t_main
    sec = clean_ing_phrase(sec_ing) if sec_ing and len(sec_ing) > 2 else t_sec
    if not sec or sec == main:
        sec = t_sec if t_sec and t_sec != main else "ervas e temperos naturais"

    arch = detect_archetype(title, cat_slug)
    h = int(hashlib.md5((slug or title).encode("utf-8")).hexdigest(), 16)

    if arch == "chilled_dessert":
        ingredients = [
            {"amount": "1", "unit": "lata", "name": "de leite condensado (395 g)"},
            {"amount": "1", "unit": "caixinha", "name": "de creme de leite (200 g)"},
            {"amount": "200", "unit": "ml", "name": "de leite integral ou leite de coco"},
            {"amount": "1", "unit": "porção", "name": f"de {sec} para saborizar e decorar"},
            {"amount": "1", "unit": "colher de sopa", "name": "de manteiga sem sal ou essência de baunilha"},
        ]
        steps = [
            {"text": f"Separe os ingredientes para {title} e misture a base cremosa em uma tigela ou panela fora do fogo.", "timer_minutes": 0},
            {"text": f"Incorpore {sec} aos poucos, mexendo com fouet ou espátula até obter textura lisa e homogênea.", "timer_minutes": 5, "timer_label": "Misturar Base"},
            {"text": "Transfira para a travessa ou forma escolhida e nivele a superfície com cuidado.", "timer_minutes": 0},
            {"text": f"Leve à geladeira por pelo menos {max(30, cook_mins)} minutos até firmar bem antes de servir.", "timer_minutes": max(30, cook_mins), "timer_label": "Geladeira"},
        ]
        faqs = [
            {"q": f"Quanto tempo {title} precisa ficar na geladeira?", "a": "O ideal é gelar por pelo menos 2 horas (ou até firmar completamente) para que a textura fique cremosa ao servir."},
            {"q": "Posso preparar na véspera?", "a": "Sim! Sobremesas geladas ficam ainda mais firmes e saborosas quando preparadas de um dia para o outro."},
        ]

    elif arch == "baked_cake":
        ingredients = [
            {"amount": "3", "unit": "unidades", "name": "de ovos em temperatura ambiente"},
            {"amount": "2", "unit": "xícaras", "name": "de farinha de trigo peneirada"},
            {"amount": "1 e 1/2", "unit": "xícara", "name": "de açúcar refinado ou demerara"},
            {"amount": "1/2", "unit": "xícara", "name": "de óleo vegetal ou manteiga derretida"},
            {"amount": "1", "unit": "xícara", "name": f"de {sec}"},
            {"amount": "1", "unit": "colher de sopa", "name": "de fermento químico em pó"},
        ]
        steps = [
            {"text": "Pré-aqueça o forno a 180°C e unte uma forma média com manteiga e farinha.", "timer_minutes": 0},
            {"text": "Bata os ovos, o açúcar e a gordura por 3 minutos até formar um creme claro e fofo.", "timer_minutes": 3, "timer_label": "Bater Base"},
            {"text": f"Adicione a farinha peneirada alternando com {sec}, misturando delicadamente, e incorpore o fermento por último.", "timer_minutes": 0},
            {"text": f"Asse em forno preaquecido a 180°C por cerca de {cook_mins} minutos até passar no teste do palito.", "timer_minutes": cook_mins, "timer_label": "Forno a 180°C"},
        ]
        faqs = [
            {"q": "Como evitar que o bolo sole no centro?", "a": "Use ingredientes em temperatura ambiente, não bata demais após adicionar o fermento e evite abrir o forno nos primeiros 25 minutos."},
            {"q": "Posso congelar fatias prontas?", "a": "Sim, embrulhe as fatias em filme plástico e congele por até 60 dias."},
        ]

    elif arch == "bakery_savory":
        ingredients = [
            {"amount": "500", "unit": "g", "name": "de massa pronta para assar ou farinha de trigo enriquecida"},
            {"amount": "350", "unit": "g", "name": f"de recheio preparado com {sec}"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva ou manteiga"},
            {"amount": "1", "unit": "unidade", "name": "de gema de ovo batida para pincelar (opcional)"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal e orégano ou ervas secas"},
        ]
        steps = [
            {"text": f"Prepare o recheio de {sec} em fogo médio até ficar bem temperado e sequinho, deixando amornar antes de rechear.", "timer_minutes": 5, "timer_label": "Recheio"},
            {"text": "Abra ou distribua a massa sobre a bancada enfarinhada e coloque porções generosas do recheio no centro.", "timer_minutes": 0},
            {"text": "Feche ou modele bem as bordas pressionando com os dedos e pincele com gema ou azeite.", "timer_minutes": 0},
            {"text": f"Leve ao forno preaquecido a 200°C (ou Air Fryer/frigideira) por {cook_mins} minutos até dourar por completo.", "timer_minutes": cook_mins, "timer_label": "Assar até Dourar"},
        ]
        faqs = [
            {"q": "Por que o recheio precisa estar frio ou morno antes de fechar a massa?", "a": "Recheio quente gera vapor dentro da massa e pode abrir ou encharcar o fundo durante o cozimento."},
            {"q": "Posso assar na Air Fryer em vez do forno?", "a": "Sim, ajuste para 180°C e asse em pequenos lotes sem sobrepor as unidades."},
        ]

    elif arch == "layered_baked":
        ingredients = [
            {"amount": "500", "unit": "g", "name": f"de {main}"},
            {"amount": "300", "unit": "g", "name": f"de base cremosa ou molho com {sec}"},
            {"amount": "200", "unit": "g", "name": "de queijo muçarela ou parmesão ralado para gratinar"},
            {"amount": "2", "unit": "dentes", "name": "de alho picados e 1 cebola média"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva, sal e pimenta-do-reino"},
        ]
        steps = [
            {"text": f"Refogue a cebola e o alho no azeite e prepare {main} até ficar bem saboroso e sem excesso de líquido.", "timer_minutes": 8, "timer_label": "Refogar Base"},
            {"text": f"Prepare a camada cremosa com {sec} e ajuste o sal.", "timer_minutes": 0},
            {"text": "Em um refratário untado, intercale camadas do recheio e do creme/molho, finalizando com o queijo ralado por cima.", "timer_minutes": 0},
            {"text": f"Leve ao forno a 200°C por {cook_mins} minutos até borbulhar e gratinar com crosta dourada.", "timer_minutes": cook_mins, "timer_label": "Gratinar"},
        ]
        faqs = [
            {"q": "Como evitar que junte água no fundo do refratário?", "a": "Deixe o refogado apurar bem antes da montagem e escorra qualquer excesso de caldo."},
            {"q": "Posso montar antes e assar só na hora de servir?", "a": "Sim! Monte no refratário, cubra com filme plástico na geladeira por até 24h e leve ao forno quando for servir."},
        ]

    elif arch == "pasta_risotto":
        ingredients = [
            {"amount": "400", "unit": "g", "name": f"de massa ou arroz apropriado para {t_main}"},
            {"amount": "250", "unit": "g", "name": f"de {sec} para o molho"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de manteiga ou azeite extravirgem"},
            {"amount": "2", "unit": "dentes", "name": "de alho amassados"},
            {"amount": "80", "unit": "g", "name": "de queijo parmesão ralado na hora"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal e pimenta moída na hora"},
        ]
        steps = [
            {"text": f"Inicie o cozimento da base de {t_main} em água fervente com sal (ou no caldo quente, no caso de risoto).", "timer_minutes": 10, "timer_label": "Cozimento Base"},
            {"text": f"Em outra panela larga, aqueça a manteiga ou azeite e prepare {sec} com o alho em fogo médio.", "timer_minutes": 5, "timer_label": "Preparar Molho"},
            {"text": "Transfira a massa/arroz para a panela do molho com um pouco da água do cozimento para emulsionar.", "timer_minutes": 0},
            {"text": "Desligue o fogo, incorpore o parmesão ralado rapidamente e sirva imediatamente.", "timer_minutes": 0},
        ]
        faqs = [
            {"q": "Para que serve reservar a água do cozimento?", "a": "O amido presente na água do cozimento ajuda a dar cremosidade e faz o molho aderir perfeitamente sem precisar de creme extra."},
            {"q": "Qual o ponto ideal para desligar o fogo?", "a": "Sempre al dente, pois o calor residual da panela continua cozinhando levemente até chegar à mesa."},
        ]

    elif arch == "fresh_skillet":
        ingredients = [
            {"amount": "2", "unit": "porções", "name": f"de {main}"},
            {"amount": "150", "unit": "g", "name": f"de {sec}"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva extravirgem"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal, pimenta-do-reino e orégano"},
            {"amount": "1/2", "unit": "unidade", "name": "de limão ou folhas frescas para finalizar"},
        ]
        steps = [
            {"text": f"Higienize, pique ou prepare {main} e deixe {sec} pronto para montagem ou frigideira.", "timer_minutes": 0},
            {"text": "Aqueça uma frigideira antiaderente com um fio de azeite em fogo médio (ou monte direto na travessa se for preparo frio).", "timer_minutes": 3, "timer_label": "Aquecer/Preparar"},
            {"text": f"Combine {main} com {sec}, ajuste o sal e a acidez e cozinhe rapidamente por {min(15, cook_mins)} minutos se for prato quente.", "timer_minutes": min(15, cook_mins), "timer_label": "Finalizar"},
            {"text": "Finalize com ervas frescas ou azeite e sirva na hora.", "timer_minutes": 0},
        ]
        faqs = [
            {"q": "Posso substituir algum ingrediente da montagem?", "a": "Sim! Receitas rápidas e de frigideira aceitam muito bem trocas por queijos leves, folhas da estação ou proteínas que você já tenha prontas."},
            {"q": "Qual o melhor momento para temperar?", "a": "Tempere saladas e wraps apenas perto da hora de servir para manter as folhas e pães crocantes."},
        ]

    elif arch == "soup_stew":
        ingredients = [
            {"amount": "600", "unit": "g", "name": f"de {main} em cubos ou pedaços"},
            {"amount": "200", "unit": "g", "name": f"de {sec}"},
            {"amount": "1", "unit": "unidade", "name": "de cebola grande e 3 dentes de alho picados"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva"},
            {"amount": "1,2", "unit": "litro", "name": "de água fervente ou caldo caseiro"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal, pimenta e cheiro-verde"},
        ]
        steps = [
            {"text": "Aqueça o azeite em panela funda e refogue a cebola e o alho por 3 minutos até perfumar.", "timer_minutes": 3, "timer_label": "Refogar Base"},
            {"text": f"Adicione {main} e mexa por alguns minutos para pegar cor e sabor no fundo da panela.", "timer_minutes": 5, "timer_label": "Selar"},
            {"text": f"Junte {sec}, cubra com o caldo quente e tempere com sal e pimenta.", "timer_minutes": 0},
            {"text": f"Cozinhe em fogo médio-baixo por {cook_mins} minutos até apurar o caldo e finalize com cheiro-verde.", "timer_minutes": cook_mins, "timer_label": "Apurar Caldo"},
        ]
        faqs = [
            {"q": "Como deixar o caldo mais encorpado naturalmente?", "a": "Cozinhe com a panela semi-tampada nos últimos 10 minutos ou amasse parte dos legumes/grãos na própria panela."},
            {"q": "Pode congelar esse caldo?", "a": "Sim, porções individuais duram até 90 dias no freezer em potes bem vedados."},
        ]

    elif arch == "airfryer_crispy":
        ingredients = [
            {"amount": "500", "unit": "g", "name": f"de {main}"},
            {"amount": "2", "unit": "colheres de sopa", "name": f"de {sec}"},
            {"amount": "1", "unit": "colher de sopa", "name": "de azeite de oliva"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal, páprica ou ervas secas"},
        ]
        steps = [
            {"text": "Pré-aqueça a Air Fryer a 200°C por 4 minutos enquanto prepara os ingredientes.", "timer_minutes": 4, "timer_label": "Pré-aquecer"},
            {"text": f"Seque bem {main}, tempere com azeite, sal e {sec} misturando de maneira uniforme.", "timer_minutes": 0},
            {"text": f"Disponha no cesto sem empilhar e asse por {cook_mins} minutos, agitando ou virando na metade do tempo.", "timer_minutes": cook_mins, "timer_label": "Air Fryer 200°C"},
            {"text": "Sirva imediatamente enquanto a casquinha está bem crocante.", "timer_minutes": 0},
        ]
        faqs = [
            {"q": "Por que não pode encher demais o cesto da Air Fryer?", "a": "O excesso de camadas bloqueia a circulação do ar quente, fazendo o alimento cozinhar no vapor em vez de dourar."},
            {"q": "Precisa usar óleo na Air Fryer?", "a": "Apenas um fio leve de azeite ou óleo ajuda os temperos a aderirem e garante cor dourada uniforme."},
        ]

    elif arch == "seafood":
        ingredients = [
            {"amount": "500", "unit": "g", "name": f"de {main} limpo"},
            {"amount": "2", "unit": "colheres de sopa", "name": f"de {sec}"},
            {"amount": "2", "unit": "dentes", "name": "de alho amassados"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite de oliva extravirgem"},
            {"amount": "1", "unit": "unidade", "name": "de limão espremido na hora e sal a gosto"},
        ]
        steps = [
            {"text": f"Seque {main} com papel-toalha e tempere com sal, pimenta, alho e metade do limão.", "timer_minutes": 5, "timer_label": "Temperar"},
            {"text": "Aqueça bem o azeite em frigideira larga, grelha ou assadeira.", "timer_minutes": 0},
            {"text": f"Cozinhe com {sec} por {min(25, cook_mins)} minutos no total, sem mexer em excesso para não desmanchar.", "timer_minutes": min(25, cook_mins), "timer_label": "Cocção"},
            {"text": "Finalize com o restante do limão ou ervas frescas e sirva na hora.", "timer_minutes": 0},
        ]
        faqs = [
            {"q": "Como não deixar o peixe ou fruto do mar borrachudo?", "a": "Respeite o tempo curto de fogo alto e retire assim que a carne ficar opaca e macia."},
            {"q": "Posso usar peixe congelado?", "a": "Sim, desde que seja descongelado lentamente na geladeira e muito bem seco antes de ir ao calor."},
        ]

    else:
        # savory_meat
        ingredients = [
            {"amount": "600", "unit": "g", "name": f"de {main}"},
            {"amount": "3", "unit": "colheres de sopa", "name": f"de {sec}"},
            {"amount": "3", "unit": "dentes", "name": "de alho picados"},
            {"amount": "2", "unit": "colheres de sopa", "name": "de azeite ou manteiga"},
            {"amount": "1", "unit": "colher de chá", "name": "de sal marinho, pimenta e ervas frescas"},
        ]
        steps = [
            {"text": f"Tempere {main} com alho, sal, pimenta e {sec}, deixando descansar por 10 minutos.", "timer_minutes": 10, "timer_label": "Temperar"},
            {"text": "Aqueça bem a panela ou chapa com azeite e sele todos os lados por 5 minutos para dourar.", "timer_minutes": 5, "timer_label": "Selar"},
            {"text": f"Prossiga o cozimento por {cook_mins} minutos até atingir o ponto dourado e suculento.", "timer_minutes": cook_mins, "timer_label": "Cozimento"},
            {"text": "Aguarde 3 minutos fora do fogo antes de fatiar ou servir para manter os sucos internos.", "timer_minutes": 3, "timer_label": "Descanso"},
        ]
        faqs = [
            {"q": "Por que descansar a carne por 3 minutos antes de cortar?", "a": "O descanso permite que os sucos se redistribuam pelas fibras, mantendo cada pedaço macio e suculento."},
            {"q": "Como reaquecer sem ressecar?", "a": "Aqueça em fogo baixo com a panela tampada e uma colher de caldo ou água."},
        ]

    # Variação extra de ordem/texto no primeiro FAQ para evitar clones idênticos
    if h % 2 == 1 and len(faqs) > 1:
        faqs = [faqs[1], faqs[0]]

    return ingredients, steps, faqs
