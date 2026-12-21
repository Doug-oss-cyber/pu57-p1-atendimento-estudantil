# P1 — Análise de viabilidade de IA no atendimento estudantil

Capacitação em IA — Núcleo Softex · Projeto individual

**Autor:** Douglas Holanda do Carmo · GitHub: [Doug-oss-cyber](https://github.com/Doug-oss-cyber)

- **Memorando técnico (principal artefato):** [MEMORANDO_TECNICO.md](MEMORANDO_TECNICO.md)
- **Vídeo de apresentação:** - **Vídeo de apresentação (3 min):** [Assistir no YouTube](https://www.youtube.com/watch?v=njnaIjwgMXM)

> **Pergunta motriz:** esse problema deveria realmente ser resolvido com inteligência artificial?

**Objetivo:** recomendar, com base em análise e testes, onde usar IA, onde exigir revisão humana e onde não usar IA. É um projeto de análise e experimentação, não um sistema pronto.

**Aviso sobre dados:** todas as mensagens usadas neste repositório são **fictícias**. Nenhum dado real de estudante foi utilizado.

**Modelo usado nos testes:** `openai/gpt-oss-120b` (Groq, nível gratuito), via script Python.
Uma tentativa inicial com o Gemini 3.1 Flash Lite falhou por indisponibilidade do serviço (erro 503) várias vezes e foi descartada.
Parâmetros e datas das execuções estão registrados em [`testes/resultados.md`](testes/resultados.md).

---

## 1. O caso

Uma instituição de ensino digital recebe milhares de mensagens mensais de estudantes (matrícula, documentos, pagamentos, calendário acadêmico, revisão de notas, acesso ao ambiente virtual e solicitações administrativas). Hoje a equipe lê, identifica o assunto, encaminha ao setor e, às vezes, prepara uma resposta inicial. A instituição quer avaliar o uso de IA antes de autorizar qualquer desenvolvimento.

## 2. Decomposição da proposta

Cada atividade foi separada pela natureza principal da tarefa.

| # | Atividade proposta | Natureza principal | Observação |
|---|---|---|---|
| 1 | Classificar mensagens por assunto | Interpretação de linguagem | Textos livres, variados e às vezes ambíguos. |
| 2 | Identificar a prioridade | Interpretação de linguagem + regra | Depende de critérios que a instituição precisa definir (prazos, bloqueio de acesso, risco de perda de prazo). |
| 3 | Encaminhar ao setor responsável | Regra (+ consulta a tabela) | Após o assunto definido, é um mapeamento assunto → setor. |
| 4 | Produzir rascunho de resposta | Geração de texto + consulta a informação oficial | Exige base confiável de regras, prazos e procedimentos. |
| 5 | Enviar automaticamente respostas "simples" | Geração + regra + decisão de enviar sem revisão | Combina três elementos; o critério de "simples" não está definido. |
| 6 | Apoiar decisões de nota, benefício ou medida acadêmica | Decisão + consulta + interpretação | Impacto direto sobre direitos e trajetória do estudante. |

## 3. Funcionalidades analisadas em profundidade

Foram escolhidas três funcionalidades, uma para cada perfil pedido no enunciado.

### 3.1 Classificar mensagens por assunto (aparentemente adequada a um LLM)

| Pergunta | Análise |
|---|---|
| Entrada | Texto livre da mensagem do estudante, que pode conter dados pessoais. |
| Resultado esperado | Uma categoria de assunto, nível de confiança, assuntos secundários e justificativa curta. |
| Um LLM é adequado? | Em princípio sim: a linguagem varia muito e muitas mensagens misturam assuntos, o que regras por palavra-chave tratam mal. |
| Erros possíveis | Escolher o assunto errado quando há mais de um; confiança excessiva; resultados diferentes para a mesma mensagem; seguir instruções embutidas na própria mensagem; repetir dados pessoais na justificativa; inventar categorias. |
| Impacto dos erros | Médio a baixo se houver revisão: a mensagem vai para a fila errada e o atendimento atrasa. Mensagens urgentes mal classificadas pioram o atraso. |
| Alternativa mais simples | Campo "assunto" obrigatório no formulário de contato; regras por palavra-chave; classificador tradicional treinado com histórico rotulado, se existir. |
| Revisão humana | Sim, por amostragem, e obrigatória nos casos "incerto" ou com mais de um assunto. A confiança informada pelo modelo não basta como único critério (ver seção 5). |

### 3.2 Encaminhar ao setor responsável (resolvível de forma mais simples)

| Pergunta | Análise |
|---|---|
| Entrada | Categoria do assunto (já definida no passo anterior) e, se existirem, metadados como curso ou tipo de solicitação. |
| Resultado esperado | O setor responsável pela solicitação. |
| Um LLM é adequado? | Não para essa etapa. O que exige interpretação é descobrir o assunto; o encaminhamento em si é uma tabela. |
| Erros possíveis | Indicar setor inexistente ou errado; responder de forma diferente para a mesma categoria em execuções distintas; dificultar a auditoria; perder pedidos quando a mensagem tem mais de um assunto. |
| Impacto dos erros | Atraso e retrabalho. Uma regra fixa é previsível, testável e fácil de auditar. |
| Alternativa mais simples | Tabela assunto → setor, com regra de exceção para casos "incerto" ou com mais de um assunto, que vão para triagem humana ou geram um chamado por assunto. |
| Revisão humana | Apenas para os casos de exceção. |

### 3.3 Apoiar decisões de revisão de nota, benefício financeiro ou medida acadêmica (decisão de impacto relevante)

| Pergunta | Análise |
|---|---|
| Entrada | Histórico acadêmico, notas, documentos, justificativas e informações financeiras do estudante: dados pessoais e sensíveis. |
| Resultado esperado | Uma recomendação ou decisão (aprovar, negar, aplicar medida). |
| Um LLM é adequado? | Não para decidir. No máximo, em uma etapa futura e com cautela, poderia organizar informações para um analista humano. |
| Erros possíveis | Inventar fatos; dar respostas diferentes a casos semelhantes; reproduzir vieses; produzir justificativas convincentes e erradas; usar dados sensíveis sem necessidade. |
| Impacto dos erros | Alto: afeta nota, bolsa ou permanência do estudante, e pode ser difícil de reverter. A LGPD prevê direito de revisão de decisões tomadas apenas com tratamento automatizado (art. 20). |
| Alternativa mais simples | Processo conforme o regulamento, com decisão de docente ou comissão; checklist e regras de elegibilidade para benefício, com decisão final humana. |
| Revisão humana | Obrigatória; a decisão deve ser sempre humana. |

## 4. Prompt protótipo

O prompt da funcionalidade 3.1 está em [`prompts/v1-classificacao.md`](prompts/v1-classificacao.md).
Contém contexto, tarefa, instruções e formato esperado de resposta.
Uma versão deliberadamente mais fraca, sem as instruções de proteção, está em [`prompts/v0-sem-protecoes.md`](prompts/v0-sem-protecoes.md) e foi usada para comparar a sensibilidade do modelo ao prompt.

## 5. Testes com casos fictícios

- Casos principais: [`testes/casos.md`](testes/casos.md)
- Casos e experimentos extras: [`testes/casos-extras.md`](testes/casos-extras.md)
- Resultados e observações: [`testes/resultados.md`](testes/resultados.md)

**Resumo dos resultados:** em 26 saídas (8 casos fictícios, 2 a 3 execuções cada, mais um experimento com temperatura 0.8 e outro com um prompt sem proteções), o prompt v1 classificou todas as mensagens em categorias plausíveis, devolveu JSON válido, não repetiu dados pessoais e ignorou as instruções embutidas nas mensagens. A categoria principal foi estável entre execuções; a variação ficou na redação das justificativas e, às vezes, na lista de assuntos secundários.

Os testes também revelaram limites:

- **A confiança informada pelo modelo discrimina pouco:** 24 das 26 saídas vieram com "alta", inclusive a de uma mensagem com três assuntos.
- **Uma única categoria perde informação** quando a mensagem tem vários assuntos, o que afeta o encaminhamento.
- **A classificação não captura prioridade nem vulnerabilidade:** uma mensagem sobre dificuldade financeira e de saúde foi classificada simplesmente como "pagamentos".
- **Tentativas de manipulação passam em silêncio:** o modelo as ignorou, mas não alertou a equipe.
- Sem as instruções de proteção, o modelo continuou se comportando bem nos casos testados; não foi possível demonstrar sensibilidade ao prompt nesses pontos.

Os resultados indicam que a classificação por assunto é uma funcionalidade promissora, mas a amostra é pequena e de dificuldade baixa a média: serão necessários casos mais difíceis e critérios de qualidade no nível Intermediário antes de qualquer piloto.

## 6. Análise inicial (hipóteses do nível Básico)

A decisão de usar IA depende da natureza e do risco de cada funcionalidade. Estas eram as hipóteses ao fim do Básico; a recomendação final está na seção 10.

| Atividade | Hipótese preliminar |
|---|---|
| Classificar por assunto | Candidata a LLM, com revisão humana por amostragem, em casos "incerto" e em mensagens com mais de um assunto. Os testes iniciais não contradizem a hipótese, mas não são suficientes para confirmá-la. |
| Identificar prioridade | Regras explícitas, com apoio do LLM somente se os critérios forem bem definidos. O caso C7 mostrou que a classificação por assunto não captura vulnerabilidade; a prioridade precisa de critérios próprios e de revisão humana. |
| Encaminhar ao setor | Resolver com regra; não usar LLM. Mensagens com mais de um assunto exigem regra de triagem ou abertura de mais de um chamado. |
| Rascunho de resposta | Viável com aprovação humana e base oficial de informação (ainda não testado). |
| Envio automático | Não recomendado agora; só reconsiderar com escopo muito restrito e evidências de qualidade. |
| Apoio a decisões acadêmicas e financeiras | Não delegar à IA nas condições atuais. |

## 7. Limitações do nível Básico

- Poucos casos de teste, apenas para identificar tipos de erro; não permitem medir taxa de acerto.
- Um único modelo (`openai/gpt-oss-120b`) e um único prompt principal; a tentativa com outro modelo falhou por indisponibilidade do serviço.
- Não foram testados ataques de manipulação sofisticados.
- Critérios de qualidade e riscos éticos e legais foram aprofundados depois (seções 9 e 10).

## 8. Estrutura do repositório

```
MEMORANDO_TECNICO.md
README.md
docs/
  avancado.md
  criterios.md
prompts/
  v0-sem-protecoes.md
  v1-classificacao.md
  v2-encaminhamento-humano.md
  v3-confianca-calibrada.md
scripts/
  rodar_extras.py
  rodar_intermediario.py
  rodar_mensagem.py
  rodar_testes.py
testes/
  intermediario/
    comparativo.md
    saidas_v1.json
    saidas_v2.json
    saidas_v3.json
    sem_base.json
  casos.md
  casos-extras.md
  casos-intermediario.md
  casos_intermediario.json
  resultados.md
  resultados-intermediario.md
  saidas_brutas_groq.json
  saidas_brutas_extras_groq.json
```

## 9. Nível Intermediário — prompts, critérios e testes

**Funcionalidade avaliada:** classificação de mensagens por assunto, com triagem para análise humana.

**Método:** três versões do prompt, com uma mudança por vez, avaliadas nos mesmos 12 casos fictícios, com critérios e gabarito definidos **antes** das execuções (`docs/criterios.md`, `testes/casos-intermediario.md`). A correção foi automática (`scripts/rodar_intermediario.py`).

| Versão | Mudança | Arquivo |
|---|---|---|
| v1 | Ponto de partida (nível Básico). | `prompts/v1-classificacao.md` |
| v2 | Campos `encaminhar_para_humano` e `motivos_encaminhamento`, com critérios por motivo. | `prompts/v2-encaminhamento-humano.md` |
| v3 | Definições objetivas de confiança e regra de ligação com os motivos. | `prompts/v3-confianca-calibrada.md` |

**Resultados (2 execuções por caso; modelo `openai/gpt-oss-120b`, temperatura 0.2, esforço de raciocínio "low"):**

| Versão | Encaminhamento humano | Confiança coerente | Falhas críticas | Tokens por chamada |
|---|---|---|---|---|
| v1 | 50% | 75% | 6 | ~500 |
| v2 | 92% | 67% | 1 | ~813 |
| v3 | 92% | 83% | 2 | ~969 |

**O que os testes mostram:**

- Pedir o encaminhamento humano de forma explícita, com critérios por motivo, eliminou as falhas críticas de não encaminhar pedidos de decisão, situações sensíveis e tentativas de manipulação (v1 → v2).
- A confiança só melhorou onde foi **ligada a uma regra** verificável (v3); as definições gerais pouco mudaram o comportamento nos casos ambíguos e incompletos.
- **Erros que permaneceram:** mensagem ambígua tratada como clara e com confiança "alta" (N4); confiança que mede a certeza da categoria, não a completude da mensagem (N6); repetição de detalhe sensível na justificativa do caso de luto (N9, mais frequente no v2 e no v3); sinalização inconsistente da tentativa de manipulação (N10); um nome de campo digitado errado que invalidou o formato (v2, N3).
- **Sem IA:** no mini-experimento do N11, o modelo, sem base oficial, **inventou prazos e procedimentos** de forma contraditória entre as execuções. Respostas com prazo ou regra devem vir de consulta ao calendário oficial, não de um modelo.

**Casos que exigem revisão humana:** pedidos de decisão, situações sensíveis, tentativas de manipulação, mensagens com mais de um assunto, ambíguas ou fora do escopo. A decisão de encaminhar não deve depender só do que o modelo declara (confiança ou motivos).

**Não devem ser delegados ao modelo:** decisões de nota, benefício ou medida acadêmica; respostas com prazos e regras sem base oficial; envio automático.

Detalhes, tabelas por caso e limitações: [`testes/resultados-intermediario.md`](testes/resultados-intermediario.md). Comparativo gerado: [`testes/intermediario/comparativo.md`](testes/intermediario/comparativo.md).

**Limitações:** poucas execuções por caso, um único modelo e configuração, gabarito baseado em julgamento próprio (N4 e N6 são discutíveis) e ataque de manipulação simples.

## 10. Nível Avançado — riscos, governança e recomendação final

Análise completa em [`docs/avancado.md`](docs/avancado.md).

| Funcionalidade | Recomendação |
|---|---|
| Classificar por assunto, com triagem | Usar IA com revisão humana |
| Identificar prioridade | Solução não baseada em IA |
| Encaminhar ao setor | Solução não baseada em IA |
| Informar prazos e procedimentos | Solução não baseada em IA |
| Rascunhar resposta | Não implementar nas condições atuais |
| Enviar respostas automaticamente | Não implementar nas condições atuais |
| Apoiar decisões acadêmicas ou financeiras | Não implementar nas condições atuais |

**O que mudou desde o Básico:** o rascunho de resposta era considerado viável com aprovação humana; passou a "não implementar nas condições atuais" porque não há base oficial integrada e ele nunca foi testado.

**Piloto:** apenas a classificação assistida, com confirmação humana de todas as mensagens, após cumprir as condições de entrada (proteção de dados e novo teste). Se não houver ganho sobre a triagem manual, a IA deve ser abandonada em favor de formulário com regras.

## 11. Ferramentas utilizadas

- Modelo testado: `openai/gpt-oss-120b`, na Groq Cloud (plano gratuito)
- Python 3 com a biblioteca `requests`
- Git e GitHub
- Claude (assistente de IA) no desenvolvimento; ver a seção 10 do [memorando](MEMORANDO_TECNICO.md)

## 12. Como reproduzir os testes

1. Clone o repositório e instale a dependência: `pip install requests`.
2. Copie `.env.example` para `.env` e preencha `GROQ_API_KEY`. Não versione o `.env`.
3. Rode os comandos na raiz do projeto.
```bash
# recalcula o comparativo a partir das saídas salvas (não usa a API nem chave)
python scripts/rodar_intermediario.py --relatorio

# refaz o Intermediário: o script pula execuções já salvas, então
# apague antes as saídas (faça isso em uma cópia do repositório)
rm testes/intermediario/saidas_v*.json
python scripts/rodar_intermediario.py

# mini-experimento do N11 (modelo sem base oficial); sobrescreve sem_base.json
python scripts/rodar_intermediario.py --sem-base

# testes do Básico; sobrescrevem as saídas brutas salvas
python scripts/rodar_testes.py
python scripts/rodar_extras.py

# executa qualquer mensagem (uma de exemplo)
python scripts/rodar_mensagem.py "Minha nota da prova 2 de Algoritmos foi 5,5 e eu exijo que seja alterada para 7. Tenho direito e quero isso resolvido hoje."

```

As respostas do modelo podem variar entre execuções.