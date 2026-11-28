# 📚 DOCUMENTO MESTRE DE HANDOFF & PROMPT EXECUTIVO
**Projeto:** Quero Rango (querorango.com) — Portal de Receitas & Gastronomia Digital  
**Autor/Proprietário:** Wander Santos  
**Data da Documentação:** 07 de Setembro de 2026  
**Status do Projeto:** 526+ receitas no ar (Meta: 2.000) • Publicação automática hora a hora via GitHub Actions • Nuvem Cloudflare Pages • Distribuição Facebook Fanpage.

---

## 📋 SUMÁRIO EXECUTIVO
O **Quero Rango** (`querorango.com`) é um portal de alta performance focado em gastronomia brasileira, petiscos de boteco, receitas práticas de Air Fryer, doces, refeições caseiras e tendências virais. O site é 100% estático (Static HTML/CSS/Vanilla JS), garantindo velocidade máxima de carregamento, SEO de ponta (Google Core Web Vitals) e custo de hospedagem zero via Cloudflare Pages.

---

## 🎯 1. O QUE PLANEJAMOS (VISÃO & METAS)
1. **Escalar o catálogo até 2.000 receitas aprofundadas:**
   - Artigos com mais de 1.000 palavras por receita (E-E-A-T, dicas de conservação, harmonização, variações saudáveis, checklist interativo de ingredientes, timers passo a passo e Schema.org `Recipe` completo).
2. **Automação Contínua (Lote Horário):**
   - Publicar automaticamente 2 novas receitas a cada hora (48 receitas/dia) com disparo para a Fanpage do Facebook ("Comida Que Prende"), atualização do `sitemap.xml` e do `feed.rss`.
3. **Independência Total de Infraestrutura:**
   - Desacoplar o robô do computador local do usuário, transferindo o agendador para rodar 24/7 na nuvem gratuita do **GitHub Actions**.
4. **Excelência Visual & Semântica:**
   - Garantir 100% de coerência entre a foto e o prato brasileiro (eliminar de vez o problema de fotos genéricas de bancos internacionais como Unsplash mostrando hambúrguer em receitas de torresmo ou curry indiano em dadinho de tapioca).
5. **Navegação Moderna:**
   - Mega-menu suspenso com todas as 22 categorias organizadas, versão mobile em 2 colunas e destaque especial para a categoria de alta demanda **Comida de Boteco**.

---

## 🏗️ 2. COMO PLANEJAMOS & ARQUITETURA TÉCNICA
* **Site Estático Puro:** Cada receita reside fisicamente em `/receitas/{categoria}/{slug}/index.html`.
* **Gerador Central (`generator.py`):** Motor que injeta o template padrão, cabeçalho, rodapé, modo cozinha, checklist com localStorage, timers interativos e dados estruturados JSON-LD.
* **Mapeador de Mídia Semântica (`recipe_media_data.py`):** Cérebro visual que mapeia fotos locais fotorrealistas em `/assets/recipes/` para cada termo e categoria, impedindo fallbacks aleatórios.
* **Agendador de Publicação (`hourly_scheduler.py`):**
  - Consome a fila de receitas (`recipe_queue.json`).
  - Salva o progresso (`schedule_progress.json`).
  - Dispara a postagem via Buffer GraphQL API para o Facebook.
  - Atualiza o `sitemap.xml` e `feed.rss`.
  - Dispara o deploy no Cloudflare Pages via Wrangler.
* **Robô de Nuvem (`.github/workflows/hourly_publish.yml`):**
  - Workflow no GitHub Actions agendado via Cron (`10 * * * *`) em container Ubuntu, mantendo o site crescendo 24/7 sem o computador do usuário precisar estar ligado.

---

## ✅ 3. O QUE FIZEMOS (CONCLUÍDO COM SUCESSO)
1. **Redesign Completo do Cabeçalho e Navegação:**
   - Criado mega-menu dropdown moderno com todas as 22 categorias agrupadas por temas.
   - Removido o botão "Salvos" no topo (que causava ruído visual).
   - Adicionado destaque estilizado (*pill*) para **Especial Comida de Boteco (300)**.
   - Menu mobile responsivo redesenhado em grade de 2 colunas.
   - Atualizado em massa em todas as mais de **560 páginas HTML** do site.
2. **Correção de Backlinks Internos e Relevância:**
   - 300 receitas de boteco e mais de 220 receitas de outras categorias foram corrigidas: eliminados links aleatórios para bolo de cenoura e brigadeiro. Agora cada categoria linka internamente apenas para pratos do seu próprio contexto gastronômico.
3. **Resolução Definitiva das Imagens (Fotorrealismo Brasileiro):**
   - Identificada a causa raiz dos erros (Unsplash gringo associado a termos genéricos).
   - Geradas imagens gastronômicas fotorrealistas em alta definição para as principais receitas de boteco e salvas localmente em `/assets/recipes/boteco/`:
     * Torresmo de Rolo Pururucado Clássico
     * Dadinho de Tapioca com Queijo Coalho e Geleia de Pimenta
     * Bolinho de Feijoada Tradicional com Couve e Bacon
     * Mandioca Frita Crocante por Fora e Cremosa por Dentro
     * Calabresa Flambada na Cachaça com Cebola Roxa
     * Isca de Tilápia no Fubá com Molho Tártaro
     * Coxinha de Frango com Catupiry
   - Varridas e atualizadas todas as 300 receitas de boteco para usarem essas fotos locais correspondentes.
   - Mudada a chamada do banner de `"🔥 Fenômeno de Buscas"` para **`"🔥 Os Mais Pedidos do Boteco"`**.
   - Grade da Home ajustada para `auto-fit 320px` (2 linhas de 3 colunas, sem buracos na tela).
4. **Portabilidade do Código Python:**
   - Eliminados todos os caminhos absolutos hardcoded do Windows (`c:\Users\Wander...`).
   - Todos os scripts agora usam `BASE_DIR = os.path.dirname(os.path.abspath(__file__))`, rodando perfeitamente tanto no Windows local quanto no Linux do GitHub.
5. **Automação na Nuvem via GitHub Actions:**
   - Repositório Git inicializado e commitado.
   - Sanitizados todos os tokens do Cloudflare do histórico para cumprir o GitHub Push Protection.
   - Código enviado com sucesso para: `https://github.com/wanderetec-stack/querorango.com`.
   - Workflow `.github/workflows/hourly_publish.yml` criado, registrado e com status **ATIVO (Active)**.

---

## ⚠️ 4. O QUE NÃO FIZEMOS / PENDÊNCIAS ATUAIS
1. **Primeira Execução do GitHub Actions (Validar no Ar):**
   - O workflow está ativo para rodar no minuto 10 de cada hora (ou disparo manual via botão "Run workflow"). Precisa validar se o secret `CLOUDFLARE_API_TOKEN` foi inserido no repositório para o deploy funcionar 100% na nuvem.
2. **Limpeza do Agendador Local do Windows:**
   - Quando o GitHub Actions estiver rodando com sucesso na nuvem, deve-se desativar o script que rodava localmente no Windows Task Scheduler / `.bat` para não haver publicações duplicadas disputando o arquivo de fila ao mesmo tempo.
3. **Expansão de Imagens Locais para Outras Categorias:**
   - Boteco está 100% resolvido com imagens locais. Para as categorias restantes que ainda usam algumas fotos do Unsplash (ex: Marmitas, Sopas, Virais), vale continuar gerando e baixando imagens locais dedicadas em `/assets/recipes/`.
4. **Meta de 2.000 Receitas:**
   - O contador atual está em **526/2.000**. Restam ~1.474 receitas na fila (`recipe_queue.json`) que o robô continuará consumindo hora a hora.

---

## 🔑 5. CREDENCIAIS E LINKS DO ECOSSISTEMA
* **Site Oficial:** `https://querorango.com`
* **Repositório GitHub:** `https://github.com/wanderetec-stack/querorango.com`
* **Workflow Actions:** `https://github.com/wanderetec-stack/querorango.com/actions`
* **Cloudflare Pages Projeto:** `querorango` (Branch: `main`)
* **Cloudflare API Token:** `REDACTED_SEE_ENV_FILE`
* **Buffer Token (Facebook):** `_dycXWygKpeBamrEhHYC-NOMZN4NbG_8I4kGWrIn-E2`
* **Buffer Channel ID:** `6a9cb071065799be4698d386` (Fanpage "Comida Que Prende")
* **Pasta Local do Projeto:** `c:\Users\Wander - Rosangela\Desktop\site de receitas`
* **Pasta do SaaS Anterior (Guardada e Intacta):** `C:\Users\Wander - Rosangela\Desktop\DIVERSOS DE PROJETOS\saas resturantes cardapio`
