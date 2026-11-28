# -*- coding: utf-8 -*-
"""
BANCO MESTRE DE RECEITAS - querorango.com
Gerador determinístico de 100.000+ receitas únicas, reais e coerentes por família culinária.
Sem sufixos artificiais ("Versão Especial", "Toque do Chef", etc.).
"""
import re
import random
try:
    from image_matcher import match_recipe_image
except Exception:
    match_recipe_image = None

def slugify(text):
    text = text.lower().strip()
    replacements = {
        'á':'a','à':'a','ã':'a','â':'a','ä':'a',
        'é':'e','è':'e','ê':'e','ë':'e',
        'í':'i','ì':'i','î':'i','ï':'i',
        'ó':'o','ò':'o','õ':'o','ô':'o','ö':'o',
        'ú':'u','ù':'u','û':'u','ü':'u',
        'ç':'c','ñ':'n'
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s-]+', '-', text)
    return text.strip('-')

# ==============================================================================
# FAMÍLIAS CULINÁRIAS (Base x Preparo x Acompanhamento/Molho)
# ==============================================================================
FAMILIAS = [
    # 1. CARNES BOVINAS & SUÍNAS (24 * 16 * 26 = 9.984 receitas)
    {
        "cat_slug": "almoco",
        "prep_time": "15 min",
        "cook_time": "35 min",
        "image_url": "/assets/recipes/picanha.jpg",
        "bases": [
            "Alcatra", "Picanha", "Maminha", "Fraldinha", "Contrafilé",
            "Filé Mignon", "Bife Ancho", "Costela Bovina", "Acém", "Patinho",
            "Coxão Mole", "Músculo Bovino", "Carne Seca", "Carne de Sol",
            "Cupim", "Costelinha Suína", "Lombo Suíno", "Pernil Suíno",
            "Panceta Suína", "Copa Lombo", "Bisteca Suína", "Linguiça Toscana",
            "Linguiça Calabresa Artesanal", "Ossobuco Bovino"
        ],
        "preparos": [
            "Assada no Forno", "Grelhada na Chapa", "Cozida na Pressão",
            "na Panela de Ferro", "Selada na Manteiga", "na Brasa",
            "Ensopada Lentamente", "ao Vinho Tinto", "na Cerveja Preta",
            "na Manteiga de Ervas", "com Crosta de Alho", "Marinada na Laranja",
            "Temperada no Chimichurri", "ao Molho Madeira", "ao Molho Gorgonzola",
            "ao Molho de Pimenta-Verde"
        ],
        "complementos": [
            "com Batatas Rústicas", "com Mandioca Cozida", "com Purê de Batata",
            "com Purê de Mandioquinha", "com Farofa de Manteiga", "com Farofa de Ovos",
            "com Arroz de Alho", "com Arroz de Brócolis", "com Cebola Caramelizada",
            "com Cogumelos Salteados", "com Legumes Assados", "com Polenta Cremosa",
            "com Vinagrete Clássico", "com Couve Refogada", "com Quiabo Grelhado",
            "com Abóbora Cabotiá Assada", "com Batata-Doce Dourada", "com Aspargos Grelhados",
            "com Feijão Tropeiro", "com Pirão de Carne", "com Pimentões Coloridos",
            "com Alho-Poró Confitado", "com Cenoura Glaceada", "com Tomate Confit",
            "com Vagem na Manteiga", "com Salada de Rúcula"
        ]
    },

    # 2. FRANGO & AVES (14 * 18 * 28 = 7.056 receitas)
    {
        "cat_slug": "frango",
        "prep_time": "15 min",
        "cook_time": "30 min",
        "image_url": "/assets/recipes/frango-assado.jpg",
        "bases": [
            "Peito de Frango", "Sobrecoxa de Frango", "Coxa de Frango",
            "Frango Caipira", "Coxinha da Asa", "Meio da Asa",
            "Filé de Frango", "Frango Desfiado", "Iscas de Frango",
            "Medalhão de Frango", "Frango Inteiro", "Peito de Peru",
            "Sobrecoxa Desossada", "Sassami de Frango"
        ],
        "preparos": [
            "Assado no Forno", "Grelhado na Chapa", "Cozido na Panela",
            "Empanado Crocante", "ao Curry Cremoso", "ao Limão Siciliano",
            "com Páprica Defumada", "ao Molho de Mostarda e Mel", "ao Molho Teriyaki",
            "ao Molho Branco", "ao Molho de Tomate Caseiro", "na Manteiga e Sálvia",
            "na Cerveja Clara", "com Ervas Finas", "ao Leite de Coco",
            "com Laranja e Alecrim", "Gratinado com Queijo", "ao Pesto de Manjericão"
        ],
        "complementos": [
            "com Batatas Douradas", "com Quiabo Refogado", "com Creme de Milho",
            "com Arroz com Açafrão", "com Purê de Batata-Doce", "com Brócolis ao Alho",
            "com Cenoura e Vagem", "com Abobrinha Grelhada", "com Farofa de Banana",
            "com Cebola Roxa Assada", "com Tomate Cereja Confit", "com Espinafre Cremoso",
            "com Couve-Flor Gratinada", "com Mandioca Frita", "com Polenta Mole",
            "com Arroz Integral Soltinho", "com Salada de Folhas Verdes", "com Milho Verde na Manteiga",
            "com Pimentão Assado", "com Cogumelos Frescos", "com Ervilha Tortinha",
            "com Batata Palha Caseira", "com Requeijão Cremoso", "com Queijo Coalho",
            "com Cuscuz Marroquino", "com Purê de Abóbora", "com Lentilha Temperada",
            "com Alho Assado"
        ]
    },

    # 3. PEIXES & FRUTOS DO MAR (18 * 16 * 24 = 6.912 receitas)
    {
        "cat_slug": "peixes",
        "prep_time": "15 min",
        "cook_time": "25 min",
        "image_url": "/assets/recipes/moqueca.jpg",
        "bases": [
            "Filé de Tilápia", "Salmão Fresco", "Bacalhau Dessalgado",
            "Filé de Robalo", "Filé de Merluza", "Postas de Cação",
            "Postas de Pintado", "Atum Fresco", "Sardinha Fresca",
            "Linguado", "Camarão Médio", "Camarão Grande",
            "Lula em Anéis", "Polvo Cozido", "Mexilhões Frescos",
            "Filé de Pescada", "Truta Fresca", "Dourado"
        ],
        "preparos": [
            "Grelhado no Azeite", "Assado em Papillote", "em Crosta de Ervas",
            "ao Leite de Coco", "na Moqueca", "ao Alho e Óleo",
            "ao Molho de Alcaparras", "ao Molho de Maracujá", "ao Limão e Coentro",
            "Empanado no Fubá", "Empanado na Farinha Panko", "Gratinado com Natas",
            "na Manteiga de Limão", "ao Molho de Camarão", "com Crosta de Gergelim",
            "no Forno com Azeite"
        ],
        "complementos": [
            "com Pirão de Peixe", "com Purê de Mandioca", "com Arroz de Coco",
            "com Batatas ao Murro", "com Banana-da-Terra Grelhada", "com Aspargos Frescos",
            "com Legumes no Vapor", "com Farofa de Dendê", "com Arroz Branco Soltinho",
            "com Purê de Inhame", "com Tomate e Pimentão", "com Cebola Roxa e Coentro",
            "com Brócolis Salteados", "com Ervilhas Frescas", "com Palmito Pupunha",
            "com Abobrinha em Rodelas", "com Alho-Poró Refogado", "com Salada Tropical",
            "com Batata-Doce Assada", "com Espinafre ao Alho", "com Milho Assado",
            "com Feijão-Fradinho", "com Mandioquinha Cozida", "com Vinagrete de Manga"
        ]
    },

    # 4. AIR FRYER (26 * 16 * 18 = 7.488 receitas)
    {
        "cat_slug": "air-fryer",
        "prep_time": "10 min",
        "cook_time": "20 min",
        "image_url": "/assets/recipes/frango-assado.jpg",
        "bases": [
            "Sobrecoxa de Frango", "Tulipa de Frango", "Filé de Peito de Frango",
            "Coxinha de Frango", "Batata Rústica", "Batata-Doce em Cubos",
            "Mandioca Pré-Cozida", "Panceta Suína", "Costelinha Suína",
            "Linguiça Calabresa", "Linguiça Toscana", "Almôndegas de Carne",
            "Hambúrguer Caseiro", "Filé de Tilápia", "Salmão em Postas",
            "Camarão Empanado", "Queijo Coalho", "Bolinho de Bacalhau",
            "Pastel de Feira", "Pão de Queijo", "Couve-Flor em Floretes",
            "Brócolis Fresco", "Abobrinha em Rodelas", "Berinjela em Cubos",
            "Grão-de-Bico Cozido", "Banana-da-Terra Madura"
        ],
        "preparos": [
            "na Air Fryer com Páprica Defumada", "na Air Fryer com Alho e Ervas",
            "na Air Fryer com Limão e Pimenta", "na Air Fryer com Mel e Mostarda",
            "na Air Fryer com Azeite e Alecrim", "na Air Fryer com Chimichurri",
            "na Air Fryer com Crosta de Parmesão", "na Air Fryer com Tempero Baiano",
            "na Air Fryer com Shoyu e Gengibre", "na Air Fryer com Curry e Cúrcuma",
            "na Air Fryer com Manteiga de Alho", "na Air Fryer Empanado na Panko",
            "na Air Fryer com Orégano e Azeite", "na Air Fryer com Cominho e Coentro",
            "na Air Fryer com Tomilho Fresco", "na Air Fryer com Pimenta Calabresa"
        ],
        "complementos": [
            "e Molho Tártaro", "e Molho de Alho Caseiro", "e Molho Barbecue",
            "e Molho Verde de Ervas", "e Geleia de Pimenta", "e Maionese Temperada",
            "e Molho de Iogurte e Hortelã", "e Vinagrete Fresco", "e Farofa Crocante",
            "e Molho Cheddar", "e Molho Rosé", "e Azeite Aromatizado",
            "e Molho Mostarda e Mel", "e Chimichurri Fresco", "e Limão Taiti",
            "e Salada Verde", "e Cream Cheese Temperado", "e Molho Pesto"
        ]
    },

    # 5. MASSAS & RISOTOS (20 * 20 * 22 = 8.800 receitas)
    {
        "cat_slug": "massas",
        "prep_time": "15 min",
        "cook_time": "25 min",
        "image_url": "/assets/recipes/feijoada.jpg",
        "bases": [
            "Espaguete", "Penne", "Fettuccine", "Tagliatelle", "Fusilli",
            "Rigatoni", "Farfalle", "Nhoque de Batata", "Nhoque de Mandioquinha",
            "Nhoque de Batata-Doce", "Lasanha", "Canelone", "Rondelli",
            "Ravióli de Queijo", "Capeletti", "Risoto de Arroz Arbóreo",
            "Risoto de Arroz Carnaroli", "Macarrão Integral", "Talharim Caseiro",
            "Conchiglione"
        ],
        "preparos": [
            "ao Molho Bolonhesa", "ao Molho Branco Béchamel", "ao Molho Quatro Queijos",
            "ao Molho Sugo Caseiro", "ao Molho Pesto de Manjericão", "ao Alho e Óleo",
            "ao Molho Gorgonzola", "ao Molho Alfredo", "ao Molho Funghi",
            "ao Molho de Tomate Seco", "ao Molho de Limão Siciliano", "ao Molho Rosé",
            "ao Molho de Abóbora Assada", "ao Molho de Espinafre", "ao Molho de Queijo Brie",
            "ao Ragù de Carne", "ao Molho de Azeite e Sálvia", "ao Molho de Parmesão",
            "ao Molho Carbonara", "ao Molho Puttanesca"
        ],
        "complementos": [
            "com Frango Desfiado", "com Carne Moída", "com Bacon Crocante",
            "com Camarão Salteado", "com Salmão em Lascas", "com Cogumelos Paris",
            "com Cogumelos Shitake", "com Calabresa Fatiada", "com Brócolis Ninja",
            "com Tomate Cereja", "com Abobrinha Grelhada", "com Aspargos Verdes",
            "com Nozes Picadas", "com Rúcula Fresca", "com Mussarela de Búfala",
            "com Presunto Cru", "com Alho-Poró", "com Ervilhas Frescas",
            "com Berinjela Assada", "com Manjericão Fresco", "com Azeitonas Pretas",
            "com Palmito Picado"
        ]
    },

    # 6. BOLOS & TORTAS DOCES (26 * 20 * 18 = 9.360 receitas)
    {
        "cat_slug": "bolos",
        "prep_time": "20 min",
        "cook_time": "40 min",
        "image_url": "/assets/recipes/bolo-cenoura.jpg",
        "bases": [
            "Bolo de Chocolate", "Bolo de Cenoura", "Bolo de Fubá", "Bolo de Milho Verde",
            "Bolo de Laranja", "Bolo de Limão", "Bolo de Maracujá", "Bolo de Banana",
            "Bolo de Maçã", "Bolo de Coco", "Bolo de Mandioca", "Bolo de Batata-Doce",
            "Bolo de Iogurte", "Bolo de Baunilha", "Bolo Red Velvet", "Bolo Formigueiro",
            "Bolo de Café", "Bolo de Amendoim", "Bolo de Nozes", "Bolo de Aveia",
            "Bolo de Abacaxi", "Bolo de Morango", "Bolo de Castanha-do-Pará", "Bolo de Tapioca",
            "Bolo de Ricota", "Bolo de Chocolate Meio Amargo"
        ],
        "preparos": [
            "com Recheio de Brigadeiro", "com Recheio de Doce de Leite", "com Recheio de Beijinho",
            "com Recheio de Maracujá", "com Recheio de Limão", "com Recheio de Morango",
            "com Recheio de Cream Cheese", "com Recheio de Ninho", "com Recheio de Prestígio",
            "com Recheio de Paçoca", "com Recheio de Goiabada", "com Recheio de Frutas Vermelhas",
            "com Recheio de Nozes", "com Recheio de Nutella Caseira", "com Recheio de Abacaxi",
            "com Recheio de Pistache", "com Recheio de Café", "com Recheio de Caramelo Salgado",
            "com Recheio de Damasco", "com Recheio de Ameixa"
        ],
        "complementos": [
            "e Cobertura de Ganache", "e Calda de Chocolate", "e Cobertura de Chantilly",
            "e Glacê de Limão", "e Calda de Caramelo", "e Cobertura de Brigadeiro Branco",
            "e Farofa Doce Crocante", "e Coco Ralado Queimado", "e Raspas de Chocolate",
            "e Calda de Laranja", "e Açúcar de Confeiteiro", "e Merengue Suíço",
            "e Castanhas Caramelizadas", "e Calda de Frutas Vermelhas", "e Doce de Leite Cremoso",
            "e Geleia de Brilho", "e Buttercream de Baunilha", "e Amêndoas Laminadas"
        ]
    },

    # 7. DOCES, PUDINS & SOBREMESAS (20 * 22 * 18 = 7.920 receitas)
    {
        "cat_slug": "sobremesas",
        "prep_time": "20 min",
        "cook_time": "25 min",
        "image_url": "/assets/recipes/bolo-cenoura.jpg",
        "bases": [
            "Pudim", "Mousse", "Pavê", "Torta Gelada", "Cheesecake",
            "Panna Cotta", "Flan", "Manjar", "Brigadeiro de Colher", "Cocada Cremosa",
            "Arroz Doce", "Canjica Cremosa", "Curau de Milho", "Quindim",
            "Bavaroise", "Sorvete Caseiro", "Parfait", "Creme Brûlée",
            "Terrine Doce", "Banoffee"
        ],
        "preparos": [
            "de Leite Condensado", "de Chocolate Amargo", "de Chocolate Branco",
            "de Maracujá", "de Limão Siciliano", "de Morango", "de Manga",
            "de Coco Fresco", "de Doce de Leite", "de Café Expresso",
            "de Paçoca", "de Leite Ninho", "de Pistache", "de Frutas Vermelhas",
            "de Abacaxi", "de Banana Caramelizada", "de Cupuaçu", "de Açaí",
            "de Baunilha", "de Ricota com Mel", "de Iogurte Grego", "de Goiaba"
        ],
        "complementos": [
            "com Calda de Caramelo", "com Calda de Frutas Vermelhas", "com Ganache Meio Amargo",
            "com Farofa de Biscoito", "com Castanha-de-Caju", "com Amêndoas Tostadas",
            "com Raspas de Limão", "com Hortelã Fresca", "com Chantilly Batido",
            "com Calda de Maracujá", "com Coco Queimado", "com Morangos Frescos",
            "com Nozes Picadas", "com Calda de Chocolate", "com Suspiros Quebrados",
            "com Geleia de Damasco", "com Mel Silvestre", "com Canela em Pó"
        ]
    },

    # 8. SOPAS, CALDOS & CREMES (24 * 18 * 18 = 7.776 receitas)
    {
        "cat_slug": "sopas",
        "prep_time": "15 min",
        "cook_time": "30 min",
        "image_url": "/assets/recipes/sopa.jpg",
        "bases": [
            "Caldo de Feijão Preto", "Caldo de Feijão Carioca", "Caldo Verde",
            "Creme de Abóbora Cabotiá", "Creme de Mandioquinha", "Creme de Mandioca",
            "Creme de Batata-Doce", "Creme de Milho Verde", "Creme de Cenoura",
            "Creme de Couve-Flor", "Creme de Brócolis", "Creme de Ervilha",
            "Creme de Lentilha", "Creme de Grão-de-Bico", "Creme de Aspargos",
            "Creme de Cogumelos", "Creme de Tomate Assado", "Creme de Inhame",
            "Canja de Galinha", "Sopa de Legumes", "Sopa Minestrone",
            "Caldo de Mocotó", "Caldo de Peixe", "Sopa de Cebola"
        ],
        "preparos": [
            "com Carne Seca Desfiada", "com Frango Desfiado", "com Bacon Crocante",
            "com Linguiça Calabresa", "com Paio Defumado", "com Costelinha Desfiada",
            "com Carne Moída Refogada", "com Camarão Salteado", "com Bacalhau em Lascas",
            "com Queijo Coalho", "com Queijo Gorgonzola", "com Queijo Parmesão",
            "com Leite de Coco", "com Gengibre e Cúrcuma", "com Alho-Poró",
            "com Requeijão Cremoso", "com Tofu Defumado", "com Ovo Pochê"
        ],
        "complementos": [
            "e Couve Fatiada Fina", "e Croutons de Alho", "e Cebolinha Fresca",
            "e Cheiro-Verde", "e Torradinhas de Azeite", "e Pimenta Biquinho",
            "e Sementes de Abóbora", "e Gergelim Tostado", "e Azeite de Ervas",
            "e Queijo Ralado", "e Pão Italiano Tostado", "e Chips de Batata",
            "e Noz-Moscada Ralada", "e Coentro Fresco", "e Manjericão",
            "e Tomilho Fresco", "e Pimenta-do-Reino", "e Alho Frito Crocante"
        ]
    },

    # 9. FIT, SALADAS & MARMITAS SAUDÁVEIS (22 * 22 * 18 = 8.712 receitas)
    {
        "cat_slug": "saudavel",
        "prep_time": "10 min",
        "cook_time": "15 min",
        "image_url": "/assets/recipes/frango-assado.jpg",
        "bases": [
            "Bowl de Quinoa", "Bowl de Arroz Integral", "Bowl de Arroz Negro",
            "Salada de Folhas Verdes", "Salada de Grão-de-Bico", "Salada de Lentilha",
            "Salada de Feijão-Fradinho", "Salada de Rúcula e Agrião", "Salada Caesar Fit",
            "Marmita de Batata-Doce", "Marmita de Mandioca Cozida", "Marmita de Abóbora Assada",
            "Marmita de Couve-Flor", "Omelete de Claras", "Crepioca Proteica",
            "Panqueca de Aveia", "Wrap Integral", "Tabule de Quinoa",
            "Cuscuz Marroquino Fit", "Salpicão Fit", "Escondidinho Fit de Batata-Doce",
            "Quibe Assado Fit"
        ],
        "preparos": [
            "com Frango Grelhado", "com Frango Desfiado", "com Patinho Moído",
            "com Salmão Grelhado", "com Tilápia Assada", "com Atum em Água",
            "com Ovos Cozidos", "com Queijo Cottage", "com Ricota Temperada",
            "com Tofu Grelhado", "com Cogumelos Salteados", "com Camarão Grelhado",
            "com Carne Desfiada Magra", "com Peito de Peru", "com Ovo Mexido",
            "com Proteína de Ervilha", "com Hambúrguer de Grão-de-Bico", "com Sardinha Assada",
            "com Sobrecoxa sem Pele", "com Filé Mignon Suíno", "com Queijo Minas Light",
            "com Tempeh Grelhado"
        ],
        "complementos": [
            "e Molho de Iogurte", "e Molho Tahine", "e Azeite e Limão",
            "e Molho de Mostarda", "e Abacate em Cubos", "e Tomate Cereja",
            "e Pepino Japonês", "e Manga em Cubos", "e Sementes de Chia",
            "e Linhaça Dourada", "e Castanha-do-Pará", "e Brócolis no Vapor",
            "e Cenoura Ralada", "e Beterraba Assada", "e Abobrinha Grelhada",
            "e Espinafre Fresco", "e Gergelim Preto", "e Hortelã Picada"
        ]
    },

    # 10. LANCHES, SALGADOS & PETISCOS DE BOTECO (20 * 24 * 16 = 7.680 receitas)
    {
        "cat_slug": "boteco",
        "prep_time": "15 min",
        "cook_time": "20 min",
        "image_url": "/assets/recipes/feijoada.jpg",
        "bases": [
            "Tapioca Recheada", "Empada Assada", "Pastel Assado", "Pastel Frito",
            "Esfiha Aberta", "Esfiha Fechada", "Coxinha Assada", "Quibe de Forno",
            "Panqueca Salgada", "Torta Salgada de Liquidificador", "Sanduíche Natural",
            "Hambúrguer Artesanal", "Bruschetta", "Pão Recheado", "Enroladinho Assado",
            "Bolinho de Arroz", "Bolinho de Mandioca", "Dadinho de Tapioca",
            "Croquete Assado", "Wrap de Frigideira"
        ],
        "preparos": [
            "de Frango com Requeijão", "de Carne Seca com Catupiry", "de Carne Moída Temperada",
            "de Calabresa com Queijo", "de Queijo Minas com Orégano", "de Presunto e Muçarela",
            "de Camarão Cremoso", "de Bacalhau Desfiado", "de Atum com Milho",
            "de Palmito Cremoso", "de Brócolis com Queijo", "de Espinafre com Ricota",
            "de Cogumelos com Alho-Poró", "de Costela Desfiada", "de Pernil Desfiado",
            "de Quatro Queijos", "de Tomate Seco com Rúcula", "de Frango com Milho",
            "de Peito de Peru com Cream Cheese", "de Queijo Coalho", "de Carne Louca",
            "de Abobrinha com Parmesão", "de Berinjela Caponata", "de Linguiça com Vinagrete"
        ],
        "complementos": [
            "e Molho de Alho", "e Molho Verde", "e Geleia de Pimenta",
            "e Maionese de Ervas", "e Molho Barbecue", "e Vinagrete Picante",
            "e Molho Tártaro", "e Ketchup Caseiro", "e Mostarda Escura",
            "e Azeite Temperado", "e Molho Rosé", "e Pimenta Biquinho",
            "e Cebola Crispy", "e Cream Cheese", "e Molho Chimichurri",
            "e Molho Cheddar"
        ]
    },

    # 11. PÃES & PADARIA ARTESANAL (18 * 18 * 16 = 5.184 receitas)
    {
        "cat_slug": "paes",
        "prep_time": "25 min",
        "cook_time": "30 min",
        "image_url": "/assets/recipes/bolo-cenoura.jpg",
        "bases": [
            "Pão Caseiro", "Pão de Forma", "Pão Integral", "Pão de Batata",
            "Pão de Mandioca", "Pão de Abóbora", "Pão de Milho", "Pão Australiano",
            "Focaccia", "Brioche", "Baguete", "Ciabatta",
            "Pão de Queijo", "Biscoito de Polvilho", "Rosca Doce", "Cuca Alemã",
            "Pão Sírio", "Scone"
        ],
        "preparos": [
            "com Fermentação Natural", "com Alecrim e Sal Grosso", "com Alho Assado",
            "com Azeitonas Pretas", "com Tomate Seco", "com Queijo Parmesão",
            "com Queijo Minas", "com Ervas Finas", "com Sementes de Linhaça e Chia",
            "com Aveia e Mel", "com Castanhas Picadas", "com Cebola Caramelizada",
            "com Calabresa Picada", "com Bacon em Cubos", "com Goiabada",
            "com Canela e Açúcar Mascavo", "com Chocolate Meio Amargo", "com Coco Ralado"
        ],
        "complementos": [
            "para o Café da Manhã", "de Casca Crocante", "Super Fofinho",
            "Feito no Liquidificador", "Sem Sova", "de Frigideira",
            "na Air Fryer", "para Sanduíches", "com Manteiga de Ervas",
            "com Patê de Ricota", "com Azeite Aromatizado", "para Servir Quente",
            "estilo Padaria", "com Cobertura Dourada", "de Massa Leve",
            "com Miolo Macio"
        ]
    },

    # 12. CULINÁRIA BRASILEIRA, MINEIRA & NORDESTINA (18 * 18 * 18 = 5.832 receitas)
    {
        "cat_slug": "regional",
        "prep_time": "20 min",
        "cook_time": "35 min",
        "image_url": "/assets/recipes/feijoada.jpg",
        "bases": [
            "Baião de Dois", "Feijão Tropeiro", "Tutu de Feijão", "Arroz Carreteiro",
            "Galinhada", "Cuscuz Nordestino", "Escondidinho", "Bobó",
            "Vatapá", "Moqueca", "Pirão", "Angu",
            "Farofa", "Feijoada", "Vaca Atolada", "Macaxeira Cozida",
            "Arroz com Pequi", "Pamonha Salgada"
        ],
        "preparos": [
            "com Carne de Sol", "com Carne Seca", "com Charque",
            "com Costelinha Suína", "com Linguiça Calabresa", "com Frango Caipira",
            "com Queijo Coalho", "com Camarão Seco", "com Peixe Branco",
            "com Torresmo Crocante", "com Bacon Defumado", "com Ovos Caipiras",
            "com Quiabo Refogado", "com Couve Mineira", "com Abóbora Madura",
            "com Banana-da-Terra", "com Feijão-Verde", "com Manteiga de Garrafa"
        ],
        "complementos": [
            "ao Coentro Fresco", "com Cheiro-Verde", "com Pimenta-de-Cheiro",
            "com Cebola Roxa", "com Alho Dourado", "com Azeite de Dendê",
            "com Leite de Coco", "com Pimenta Biquinho", "com Vinagrete",
            "com Farinha de Mandioca", "com Ovo Frito", "com Nata Fresca",
            "com Limão Espremido", "com Tomate Maduro", "com Pimentão Verde",
            "com Açafrão-da-Terra", "com Cominho Moído", "com Colorau"
        ]
    },

    # 13. VEGETARIANO & VEGANO (18 * 20 * 18 = 6.480 receitas)
    {
        "cat_slug": "vegetarianas",
        "prep_time": "15 min",
        "cook_time": "25 min",
        "image_url": "/assets/recipes/sopa.jpg",
        "bases": [
            "Strogonoff", "Moqueca", "Feijoada Vegana", "Lasanha", "Escondidinho",
            "Curry", "Hambúrguer Vegetal", "Almôndegas Vegetais", "Quibe Vegano",
            "Torta Salgada", "Risoto", "Nhoque", "Bolonhesa Vegetal",
            "Picadinho", "Fricassê", "Bobó Vegano", "Yakisoba Vegetariano",
            "Chili Vegano"
        ],
        "preparos": [
            "de Grão-de-Bico", "de Lentilha", "de Feijão Preto",
            "de Cogumelos Shitake", "de Cogumelos Shimeji", "de Cogumelos Paris",
            "de Proteína de Soja", "de Jaca Verde Desfiada", "de Palmito Pupunha",
            "de Berinjela", "de Abobrinha", "de Couve-Flor",
            "de Brócolis", "de Banana-da-Terra", "de Tofu Defumado",
            "de Abóbora Cabotiá", "de Batata-Doce", "de Mandioquinha",
            "de Espinafre", "de Ervilha"
        ],
        "complementos": [
            "com Leite de Coco", "com Creme de Castanha", "com Molho de Tomate Caseiro",
            "com Tahine e Limão", "com Ervas Provençais", "com Cúrcuma e Gengibre",
            "com Pimentões Coloridos", "com Cebola Caramelizada", "com Alho-Poró",
            "com Manjericão Fresco", "com Coentro e Cominho", "com Shoyu e Gergelim",
            "com Páprica Defumada", "com Alecrim Fresco", "com Azeite Extravirgem",
            "com Sementes de Girassol", "com Castanha-de-Caju", "com Nozes Picadas"
        ]
    },

    # 14. BEBIDAS, SUCOS, VITAMINAS & DRINKS (22 * 18 * 14 = 5.544 receitas)
    {
        "cat_slug": "cafe-da-manha",
        "prep_time": "5 min",
        "cook_time": "5 min",
        "image_url": "/assets/recipes/bolo-cenoura.jpg",
        "bases": [
            "Suco Natural", "Suco Detox", "Smoothie Cremoso", "Vitamina",
            "Milkshake Caseiro", "Limonada", "Chá Gelado", "Água Saborizada",
            "Café Gelado", "Chocolate Quente", "Cappuccino Caseiro", "Matcha Latte",
            "Batida Sem Álcool", "Mocktail", "Caipirinha Sem Álcool", "Iogurte Batido",
            "Lassi", "Frapê", "Suco Funcional", "Chá Quente Aromático",
            "Shake Proteico", "Soda Italiana Caseira"
        ],
        "preparos": [
            "de Maracujá", "de Limão Siciliano", "de Limão Taiti", "de Morango",
            "de Abacaxi", "de Manga", "de Melancia", "de Laranja",
            "de Acerola", "de Caju", "de Goiaba", "de Açaí",
            "de Banana", "de Abacate", "de Coco Verde", "de Maçã Verde",
            "de Frutas Vermelhas", "de Cupuaçu"
        ],
        "complementos": [
            "com Hortelã Fresca", "com Gengibre", "com Couve-Manteiga",
            "com Manjericão", "com Alecrim", "com Canela",
            "com Mel de Abelha", "com Leite de Coco", "com Leite de Aveia",
            "com Iogurte Natural", "com Sementes de Chia", "com Cúrcuma",
            "com Capim-Limão", "com Baunilha"
        ]
    }
]

def total_possible_recipes():
    total = 0
    for fam in FAMILIAS:
        total += len(fam["bases"]) * len(fam["preparos"]) * len(fam["complementos"])
    return total

def generate_recipe_at_index(fam, b_idx, p_idx, c_idx):
    base = fam["bases"][b_idx]
    prep = fam["preparos"][p_idx]
    comp = fam["complementos"][c_idx]
    title = f"{base} {prep} {comp}"
    slug = slugify(title)
    img = match_recipe_image(title, fam["cat_slug"], base) if match_recipe_image else fam["image_url"]
    return {
        "category_slug": fam["cat_slug"],
        "title": title,
        "slug": slug,
        "main_ingredient": base.lower(),
        "secondary_ingredient": f"{prep.lower()} e {comp.lower()}",
        "cook_time": fam["cook_time"],
        "prep_time": fam["prep_time"],
        "image_url": img
    }

def get_deterministic_recipes(count, used_slugs, seed=2026):
    """
    Gera até `count` receitas únicas (não presentes em `used_slugs`)
    percorrendo as 100.000+ combinações de forma embaralhada determinística
    para variar as categorias em todos os lotes diários.
    """
    coords = []
    for f_idx, fam in enumerate(FAMILIAS):
        nb = len(fam["bases"])
        np_ = len(fam["preparos"])
        nc = len(fam["complementos"])
        for b in range(nb):
            for p in range(np_):
                for c in range(nc):
                    coords.append((f_idx, b, p, c))

    rng = random.Random(seed)
    rng.shuffle(coords)

    result = []
    for f_idx, b, p, c in coords:
        if len(result) >= count:
            break
        rec = generate_recipe_at_index(FAMILIAS[f_idx], b, p, c)
        if rec["slug"] not in used_slugs:
            used_slugs.add(rec["slug"])
            result.append(rec)

    return result

if __name__ == "__main__":
    print(f"Total de receitas unicas possiveis no banco: {total_possible_recipes():,}")
