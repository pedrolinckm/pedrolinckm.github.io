# Como atualizar o site

## Publicações (automático)

Todo dia o workflow **Sincronizar publicações** (aba *Actions*) consulta:

1. **ORCID** (`author.orcid` no `_config.yml`): fonte principal.
2. **arXiv**: o feed `arxiv.org/a/<seu ORCID>`, que só funciona se o ORCID estiver ligado à sua conta do arXiv.
3. **Google Scholar** (opcional): via [SerpApi](https://serpapi.com), porque o Scholar não tem API e bloqueia robôs. Para ligar, crie uma conta gratuita, copie a API key e salve em *Settings > Secrets and variables > Actions > New repository secret* com o nome `SERPAPI_KEY`.

Os dados são completados pelo Crossref (autores, revista, volume, resumo) e pela API do arXiv. Quando há algo novo, o workflow cria o arquivo em `_publications/` e o site se reconstrói sozinho. Para rodar na hora: *Actions > Sincronizar publicações > Run workflow*.

### Para o ORCID receber seus trabalhos sozinho (configurar uma vez)

- **Artigos publicados**: no ORCID, *Works > Add > Search & link > Crossref Metadata Search* e autorize o Crossref. Quando uma revista registrar um DOI com o seu ORCID (informe o ORCID ao submeter), o Crossref manda o trabalho para a caixa de entrada do ORCID; aprove uma vez e as próximas entram sozinhas.
- **Preprints do arXiv**: em [DataCite Commons](https://commons.datacite.org), faça login com o ORCID e ative *ORCID Auto-Update*. Ligue também o ORCID na sua conta do arXiv (*user page > Link ORCID iD*), o que ativa a fonte 2 acima.

### Regras

- Arquivos criados pelo sincronizador têm `auto_sync: true` e são atualizados sozinhos.
- Arquivos escritos à mão **não são sobrescritos**. Exceção: se um trabalho `inpreparation` ou `preprints` sair publicado, ele é promovido (mudam só `category`, `venue`, `date`, `paperurl`, `doi` e `citation`; título, resumo e texto ficam). Para travar um arquivo, ponha `auto_sync: false` nele.
- Nada é apagado. Para esconder algo, adicione o título, DOI ou ID do arXiv em `_data/publications_ignore.yml`.
- Trabalhos "em preparação" continuam manuais: crie o arquivo em `_publications/` com `category: inpreparation`. A extensão precisa ser **`.md`** (com `.txt` a página não abre). Equações no resumo vão entre `$$ ... $$`, e não use `\%` (escreva só `%`).

## Teaching

A página Teaching tem duas partes:

- **Lecture notes**: as disciplinas com PDFs publicados, cada uma com página própria. Hoje são Cálculo 4 (`lecture-notes/calculus-4/`) e Álgebra Linear 1 (`lecture-notes/linear-algebra/`).
- **Other courses taught**: uma tabela, sem links, com as outras disciplinas. Ela vem de `past_courses` em `_data/teaching_other.yml`; para acrescentar ou corrigir uma disciplina, edite esse arquivo. As monitorias e o minicurso ficam no mesmo arquivo.

Para subir notas de uma disciplina que já tem página: no GitHub, abra a pasta dela em `lecture-notes/`, *Add file > Upload files*, arraste os PDFs e *Commit changes*. Em um ou dois minutos eles aparecem na página da disciplina. O título de cada item é o nome do arquivo e a ordem é por nome, com números comparados como números:

| Nome do arquivo | Aparece como |
|---|---|
| `Aula 03 - Leis de Newton.pdf` | Aula 03 - Leis de Newton |
| `lista_de_exercicios_1.pdf` | Lista de exercicios 1 |

Para dar página própria a uma disciplina da tabela (porque agora ela tem PDFs): tire-a de `past_courses`, copie um arquivo de `_teaching/` com um nome novo, ajuste o cabeçalho e suba os PDFs em `lecture-notes/<pasta>/`:

```yaml
---
title: "Quantum Mechanics 1"
title_pt: "Mecânica Quântica 1"
collection: teaching
type: Undergraduate course
department: physics          # ou math
venue: Universidade Federal de Pernambuco, Physics Department
location: Recife, Brazil
semesters: ['2027.1']
date: 2027-03-01             # início do semestre mais recente (define a ordem)
permalink: /teaching/mecanica-quantica-1/
excerpt: Uma frase sobre a disciplina.
lecture_notes: mecanica-quantica-1
---
```

Os endereços antigos das disciplinas que viraram linhas da tabela redirecionam para /teaching/.

### Notas antigas nos Releases

As notas de Álgebra Linear e Cálculo 4 continuam nos Releases e estão listadas em `_data/lectures_linear_algebra.yml` e `_data/lectures_calculus_4.yml`. Notas novas desses cursos podem ir direto em `lecture-notes/linear-algebra/` e `lecture-notes/calculus-4/`; elas aparecem depois das antigas.

## Talks and posters

Palestras e pôsteres ficam em `_talks/`. Um arquivo com `type: Poster` aparece na seção Posters; os outros, em Talks.

Toda segunda-feira o workflow **Sincronizar pôsteres do Lattes** (aba *Actions*) abre o seu Currículo Lattes e cria um arquivo em `_talks/` para cada pôster que ainda não está no site. Ele nunca apaga nem reescreve arquivos, então dá para corrigir à vontade o título, o evento ou a data de um pôster criado. Para rodar na hora: *Actions > Sincronizar pôsteres do Lattes > Run workflow*.

O Lattes monta a página com JavaScript e pode mudar ou bloquear robôs. Se o workflow falhar, a execução guarda a página baixada (artefato `lattes-debug`). A alternativa que sempre funciona: no Lattes, exporte o currículo em XML e salve como `_data/lattes/curriculo.xml`; o workflow passa a ler esse arquivo. Para que um pôster não volte, ponha o título em `_data/lattes_ignore.yml`.

## Quantum Recife

A página está escondida (`published: false` em `_pages/quantum-recife.md`) e saiu do menu. Os dados continuam em `_data/quantum_recife.yml`. Para mostrar de novo, apague essa linha e devolva o link em `_data/navigation.yml`.

## Observação

O GitHub desativa workflows agendados em repositórios públicos depois de 60 dias sem nenhum commit. Se isso acontecer, você recebe um e-mail; basta reativar em *Actions*.

## Simulações

Cada simulação é um arquivo em `_simulations/` mais um script em `assets/simulations/`. A galeria em `/simulations/` se monta sozinha a partir desses arquivos.

Para adicionar uma:

1. Crie `assets/simulations/minha-simulacao.js`. O script procura o próprio bloco pela `id` e pode usar os utilitários de `assets/simulations/sim-common.js` (`Sim.fitCanvas`, `Sim.colors`, `Sim.onThemeChange`, `Sim.bindRange` e outros), que já cuidam de tela retina e do modo escuro. Os scripts existentes servem de modelo.
2. Crie `_simulations/minha-simulacao.md`:

   ```markdown
   ---
   title: "Nome da simulação"
   excerpt: "Uma ou duas frases que aparecem no cartão da galeria."
   order: 6
   thumbnail: /images/simulations/minha-simulacao.png
   sim_script: minha-simulacao.js
   ---

   <div class="sim" id="minha-simulacao">
     <div class="sim__views">
       <div class="sim__stage"><canvas data-role="canvas"></canvas></div>
     </div>
     <div class="sim__panel">
       <!-- botões (sim-btn), campos (sim__field), leituras (sim__readout) -->
     </div>
   </div>

   ## A física

   Texto em Markdown, com equações entre $$ ... $$.
   ```

3. Ponha uma imagem 16:10 em `images/simulations/` para o cartão (uma captura de tela da própria simulação serve).

Regras práticas:

- Não escreva `<script>` dentro do `.md`: o layout do tema compacta o HTML e quebra scripts embutidos. Todo código vai no `.js`.
- Dentro das equações, use `\lvert`/`\rvert` em vez de `|` e `\lt` em vez de `<`, para o Markdown não confundir com tabela ou HTML.
- `order` define a posição na galeria.

## Visual

As cores ficam em `_sass/theme/_linck_light.scss` e `_sass/theme/_linck_dark.scss`. Os ajustes de tipografia, cabeçalho e listas ficam em `_sass/layout/_linck.scss`, e os controles das simulações em `_sass/layout/_simulations.scss`. Para voltar às cores antigas, troque `site_theme` no `_config.yml` para `"contrast"` (a tipografia e a faixa espectral continuam; elas saem removendo `"layout/linck"` de `assets/css/main.scss`).
