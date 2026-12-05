# P1 — Análise de viabilidade de IA no atendimento estudantil (nível Básico)

Capacitação em IA — Núcleo Softex · Projeto individual

> **Pergunta motriz:** esse problema deveria realmente ser resolvido com inteligência artificial?

**Aviso sobre dados:** todas as mensagens usadas neste repositório são **fictícias**. Nenhum dado real de estudante foi utilizado.

**Modelo usado nos testes:** Gemini 3.1 Flash Lite (nível gratuito), via script Python.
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
| Revisão humana | Sim, por amostragem, e obrigatória nos casos "incerto" ou de baixa confiança. |

### 3.2 Encaminhar ao setor responsável (resolvível de forma mais simples)

| Pergunta | Análise |
|---|---|
| Entrada | Categoria do assunto (já definida no passo anterior) e, se existirem, metadados como curso ou tipo de solicitação. |
| Resultado esperado | O setor responsável pela solicitação. |
| Um LLM é adequado? | Não para essa etapa. O que exige interpretação é descobrir o assunto; o encaminhamento em si é uma tabela. |
| Erros possíveis | Indicar setor inexistente ou errado; responder de forma diferente para a mesma categoria em execuções distintas; dificultar a auditoria. |
| Impacto dos erros | Atraso e retrabalho. Uma regra fixa é previsível, testável e fácil de auditar. |
| Alternativa mais simples | Tabela assunto → setor, com regra de exceção para casos "incerto" ou com mais de um assunto, que vão para triagem humana. |
| Revisão humana | Apenas para os casos de exceção. |

### 3.3 Apoiar decisões de revisão de nota, benefício financeiro ou medida acadêmica (decisão de impacto relevante)

| Pergunta | Análise |
|---|---|
| Entrada | Histórico acadêmico, notas, documentos, justificativas e informações financeiras do estudante: dados pessoais e sensíveis. |
| Resultado esperado | Uma recomendação ou decisão (aprovar, negar, aplicar medida). |
| Um LLM é adequado? | Não para decidir. No máximo, em uma etapa futura e com cautela, poderia organizar informações para um analista humano. |
| Erros possíveis | Inventar fatos; dar respostas diferentes a casos semelhantes; reproduzir vieses; produzir justificativas convincentes e erradas; usar dados sensíveis sem necessidade. |
| Impacto dos erros | Alto: afeta nota, bolsa ou permanência do estudante, e pode ser difícil de reverter. A LGPD prevê direito de revisão de decisões tomadas apenas com tratamento automatizado (verificar o texto da lei para a citação exata na versão final). |
| Alternativa mais simples | Processo conforme o regulamento, com decisão de docente ou comissão; checklist e regras de elegibilidade para benefício, com decisão final humana. |
| Revisão humana | Obrigatória; a decisão deve ser sempre humana. |

## 4. Prompt protótipo

O prompt da funcionalidade 3.1 está em [`prompts/v1-classificacao.md`](prompts/v1-classificacao.md).
Contém contexto, tarefa, instruções e formato esperado de resposta.

## 5. Testes com casos fictícios

- Casos: [`testes/casos.md`](testes/casos.md)
- Resultados e observações: [`testes/resultados.md`](testes/resultados.md)

**Resumo dos resultados:** _[Preencher só depois de executar os testes: quantos acertos, onde errou, houve variação entre execuções, houve alucinação ou vazamento de dados pessoais, o modelo resistiu à instrução embutida?]_

## 6. Análise inicial

A decisão de usar IA depende da natureza e do risco de cada funcionalidade. Hipóteses a validar nos próximos níveis:

| Atividade | Hipótese preliminar |
|---|---|
| Classificar por assunto | Candidata a LLM, com revisão humana por amostragem e em casos de baixa confiança. |
| Identificar prioridade | Regras explícitas, com apoio do LLM somente se os critérios forem bem definidos. |
| Encaminhar ao setor | Resolver com regra; não usar LLM. |
| Rascunho de resposta | Viável com aprovação humana e base oficial de informação. |
| Envio automático | Não recomendado agora; só reconsiderar com escopo muito restrito e evidências de qualidade. |
| Apoio a decisões acadêmicas e financeiras | Não delegar à IA nas condições atuais. |

_[Preencher só depois dos testes: o que os resultados confirmam ou mudam nessas hipóteses.]_

## 7. Limitações desta etapa

- Poucos casos de teste, apenas para identificar tipos de erro; não permitem medir taxa de acerto.
- Um único modelo e um único prompt.
- Critérios de qualidade e riscos éticos e legais serão aprofundados nos níveis Intermediário e Avançado.

## 8. Estrutura do repositório

```
README.md
prompts/v1-classificacao.md
testes/casos.md
testes/resultados.md
```