# Nível Avançado — riscos, governança e recomendação final

Este documento consolida os níveis Básico e Intermediário para a direção decidir o que testar, o que modificar, o que manter sob responsabilidade humana e o que não implementar.

Todas as mensagens testadas são fictícias. Os prazos, limites e percentuais propostos aqui são pontos de partida a serem validados pela instituição, não resultados medidos.

## 1. Resumo para a direção

| Decisão | O quê |
|---|---|
| **Testar** | Classificação por assunto com sugestão de triagem, em piloto assistido (um atendente confirma cada mensagem). |
| **Modificar antes do piloto** | Retirar a justificativa livre da saída, mascarar identificadores, barrar por regra as mensagens sensíveis e validar o formato da resposta. |
| **Manter sob responsabilidade humana** | Notas, benefícios, medidas acadêmicas, situações sensíveis e a resposta final ao estudante. |
| **Não implementar agora** | Rascunho de resposta por IA, envio automático e IA em decisões acadêmicas ou financeiras. |

## 2. Base de evidências e seus limites

| Evidência | O que sustenta |
|---|---|
| Básico: 26 saídas, 24 com confiança "alta" | A confiança declarada discrimina pouco. |
| Intermediário: encaminhamento humano de 50% (v1) para 92% (v2 e v3) | Critérios explícitos melhoram a triagem. |
| N4: ambiguidade não sinalizada (v2 e v3, 2 de 2 execuções cada) | O modelo pode errar com segurança. |
| N9: detalhe do luto repetido na justificativa (3 de 4 execuções em v2 e v3) | Instrução no prompt não garante minimização. |
| N10: encaminhado sempre, mas manipulação sinalizada em 2 de 4 execuções (v2 e v3) | A detecção de manipulação é inconsistente. |
| N3 (v2): nome de campo escrito errado | A saída precisa de validação por código. |
| N11 sem base oficial: prazos inventados e contraditórios | O modelo não serve como fonte de prazos e regras. |

**Não foi testado:** identificação de prioridade, rascunho de resposta com base oficial, envio automático, viés entre grupos ou formas de escrever, áudio, imagens e anexos, ataques elaborados, volume real e comparação com a alternativa sem IA. São 12 casos com 2 execuções, um modelo e um gabarito feito por uma pessoa: os números indicam tipos de erro, não taxas de acerto.

## 3. Dados pessoais, finalidade e necessidade

| Funcionalidade | Finalidade | Dados necessários | Dados que não devem ser usados |
|---|---|---|---|
| Classificar por assunto | Direcionar a mensagem à fila certa | Texto da mensagem, com identificadores mascarados | Nome, CPF, telefone, e-mail, matrícula, histórico, situação financeira |
| Priorizar | Ordenar a fila | Assunto, data de chegada, prazos oficiais, indicadores objetivos (ex.: acesso bloqueado) | Perfil do estudante, histórico de reclamações, inferências sobre saúde ou renda |
| Encaminhar | Definir o setor | Categoria | O texto da mensagem não é necessário para a regra |
| Rascunhar resposta | Apoiar o atendente | Pergunta e trecho oficial aplicável | Cadastro completo do estudante |
| Apoiar decisões | Instruir o processo | Definidos pelo regulamento, tratados só por pessoas autorizadas | Nenhum dado enviado a modelo externo |

Pontos legais a confirmar com o encarregado de dados (DPO) da instituição antes de usar dados reais (esta análise não é um parecer jurídico):

- **Dados sensíveis (LGPD, art. 11):** mensagens livres podem trazer saúde, religião e outros dados sensíveis mesmo sem ninguém pedir.
- **Crianças e adolescentes (art. 14):** verificar se há estudantes menores de 18 anos.
- **Transferência internacional (art. 33):** os testes usaram a Groq, cujos dados retidos ficam nos Estados Unidos. É preciso definir o mecanismo de transferência e o contrato de operador. A documentação da Groq cita cláusulas contratuais padrão de forma genérica; confirmar se atendem às exigidas pela ANPD (Resolução CD/ANPD nº 19/2024).
- **Retenção no provedor:** segundo a [documentação da Groq](https://console.groq.com/docs/your-data) (consultada em dezembro de 2026), requisições de inferência não são retidas por padrão, mas podem ser registradas por até 30 dias em casos de falha ou suspeita de abuso. A opção *Zero Data Retention* desativa esse registro e deve ser ligada antes de qualquer dado real.
- **Decisões automatizadas (art. 20):** há direito de pedir revisão de decisões tomadas unicamente por tratamento automatizado. O texto em vigor não exige que a revisão seja feita por pessoa; esta análise recomenda que seja, como regra da instituição.
- **Relatório de impacto (art. 38):** elaborar antes do piloto.

## 4. Riscos e mitigações

| ID | Risco | Onde | Controle concreto | Responsável |
|---|---|---|---|---|
| R1 | Envio de dados pessoais a provedor externo | Classificação | Mascarar CPF, telefone, e-mail e matrícula por código antes do envio; não enviar nome nem cadastro; ligar *Zero Data Retention*; contrato de operador assinado. | TI e DPO |
| R2 | Dados sensíveis no texto livre | Classificação | Regra local com lista de termos (luto, doença, desemprego, violência etc.) que envia direto à fila humana, sem chamar o modelo. A lista falha em casos indiretos: revisar mensalmente o que escapou. | Atendimento e TI |
| R3 | Uso para outra finalidade | Todas | Registrar a finalidade "triagem"; proibir usar as saídas para perfil, cobrança, avaliação do estudante ou treinamento de modelo. | DPO |
| R4 | Coleta além do necessário | Classificação | Remover o campo `justificativa` (o N9 mostrou vazamento nele); enviar uma mensagem por chamada, sem histórico. | TI |
| R5 | Armazenamento excessivo | Todas | A mensagem fica apenas no sistema de atendimento. O registro do piloto guarda ID, categoria, motivos, correção humana e versões, sem o texto, por até 90 dias após o fim do piloto. | TI e DPO |
| R6 | Acesso indevido | Todas | Perfis de acesso por setor; fila sensível restrita; chave de API em cofre ou variável de ambiente, com rotação a cada 90 dias e após saída de quem a conhecia; registro de quem consultou. | TI |
| R7 | Viés contra quem escreve pouco, com erros ou gírias, ou de outra região | Classificação e prioridade | Medir a taxa de correção por tipo de mensagem (curta, com erros, com vários assuntos); nenhuma mensagem perde posição na fila por causa da saída do modelo; incluir esses perfis nos casos de teste. | Coordenação de atendimento |
| R8 | Resposta incorreta apresentada como fato | Rascunho e envio | Não gerar prazos nem regras com o modelo; usar texto do calendário ou da FAQ oficial, com data e fonte. | Secretaria |
| R9 | Confiança alta em mensagem ambígua (N4, N6) | Classificação | Não exibir a confiança como garantia nem usá-la para dispensar revisão; no piloto, um humano confirma todas. | Atendimento |
| R10 | Dificuldade de explicar | Classificação | Exibir categoria, motivos de encaminhamento e regra acionada. A explicação gerada pelo modelo não é prova de como ele decidiu. | TI |
| R11 | Automação de decisão acadêmica ou financeira | Apoio a decisões | O modelo não recebe o processo; o sistema não tem ação de aprovar, negar ou alterar nota; decisão assinada por docente ou comissão. | Coordenação acadêmica |
| R12 | Manipulação por instrução na mensagem | Classificação | Manter delimitadores; aceitar só categorias da lista; a saída não dispara ações nem eleva prioridade. | TI |
| R13 | Formato inválido ou campo errado | Classificação | Validar contra um esquema; uma nova tentativa; se falhar, fila humana. | TI |
| R14 | Provedor indisponível, limite de uso ou troca de modelo | Classificação | Atendimento continua pela triagem manual; fixar o modelo; repetir os casos de teste antes de trocar modelo ou prompt. A primeira tentativa do projeto falhou com erro 503. | TI |
| R15 | Responsabilidade indefinida por erros | Todas | Nomear um dono do processo; o atendente que confirma corrige a categoria; a instituição responde perante o estudante, não o modelo nem o atendente isoladamente. | Direção |
| R16 | Estudante sem como contestar | Todas | Informar que há triagem assistida; canal para pedir revisão por pessoa, com resposta em até 5 dias úteis. | Secretaria |
| R17 | Atendente aceitar a sugestão sem ler (viés de automação) | Classificação | Mostrar a mensagem antes da sugestão; auditar semanalmente uma amostra de 10% das confirmadas sem correção. | Coordenação de atendimento |

**Registro de versões:** cada saída deve guardar versão do prompt, identificador do modelo, temperatura, esforço de raciocínio, versão da lista de termos e data.

## 5. Recomendação por funcionalidade

| Funcionalidade | Classificação | Justificativa |
|---|---|---|
| Classificar por assunto, com triagem | **Usar IA com revisão humana** | Linguagem livre é difícil para regras simples; a categoria foi aceita em 92% das execuções nas três versões. N4, N6 e N9 impedem uso sem revisão. A vantagem sobre um campo "assunto" no formulário ainda não foi medida. |
| Identificar prioridade | **Usar solução não baseada em IA** | Não há critérios institucionais nem testes. O C7 mostrou que a classificação não capta vulnerabilidade. Usar regras de prazo e bloqueio, com ajuste humano. |
| Encaminhar ao setor | **Usar solução não baseada em IA** | Depois da categoria, é uma tabela assunto → setor: previsível e auditável. |
| Informar prazos e procedimentos | **Usar solução não baseada em IA** | No N11, o modelo inventou respostas contraditórias. Consultar calendário e FAQ oficiais. |
| Rascunhar resposta | **Não implementar nas condições atuais** | Não há base oficial integrada nem teste do rascunho. Modelos de texto prontos atendem os casos comuns. |
| Enviar respostas automaticamente | **Não implementar nas condições atuais** | "Simples" não está definido e o N4 mostrou erro com confiança alta. |
| Apoiar decisões de nota, benefício ou medida acadêmica | **Não implementar nas condições atuais** | Alto impacto, difícil reversão, dados sensíveis e nenhum teste que justifique. O processo segue humano; checklists sem IA podem ajudar. |

## 6. Proposta de piloto de baixo risco

Há **uma** funcionalidade que justifica um piloto: a classificação por assunto com triagem. É de baixo risco **somente** no formato assistido abaixo e depois das condições de entrada. Os resultados atuais não autorizam operação sem revisão.

### Condições de entrada (todas)

1. Mascaramento, filtro de sensíveis, validação de formato e remoção da `justificativa` implementados.
2. Essa nova versão do prompt testada de novo: os 12 casos atuais e pelo menos 50 casos fictícios ou anonimizados novos, rotulados por duas pessoas, com 3 execuções cada.
3. Nesse teste: categoria correta em pelo menos 85%, nenhum caso sensível ou de decisão sem encaminhamento (pelo modelo ou pela regra) e nenhum identificador enviado ao provedor.
4. Contrato, mecanismo de transferência, *Zero Data Retention* e relatório de impacto aprovados pelo DPO.

### Desenho

| Item | Definição |
|---|---|
| Funcionalidade | Sugerir categoria e indicar motivo de atenção humana. |
| Usuário e setor | Atendentes da secretaria (triagem). |
| Dados | Texto da mensagem com identificadores mascarados. |
| Duração e volume | 4 semanas, até 100 mensagens por dia. Com cerca de 970 tokens por chamada (medido na v3), são cerca de 97 mil tokens por dia, dentro dos 200 mil do plano gratuito usado nos testes. A versão nova precisa ser medida. |
| Comparação | Metade das mensagens com sugestão e metade em triagem manual, distribuídas ao acaso, para medir se há ganho real. |
| Limites de atuação | Não responde, não encaminha sozinho, não muda prioridade, não acessa sistemas acadêmicos e não decide. |
| Intervenção humana | Confirmação de todas as mensagens. Sensíveis, pedidos de decisão, manipulação, vários assuntos, ambíguas e fora do escopo vão para análise sem atalho. |

### Critérios de qualidade

- Categoria aceita sem correção: pelo menos 85%.
- Casos que exigiam atenção humana e foram sinalizados (modelo ou regra): pelo menos 95%.
- Saídas inválidas após nova tentativa: menos de 1%.
- Tempo médio de triagem: pelo menos 20% menor que o do grupo manual.
- Encaminhamentos errados: não superiores aos do grupo manual.

### Critérios de interrupção

- **Imediata:** identificador ou mensagem barrada pelo filtro enviado ao provedor; acesso indevido; saída do modelo disparando ação automática.
- **Imediata:** dano a estudante atribuído à sugestão (por exemplo, prazo perdido em caso sensível).
- **Semanal:** categoria aceita abaixo de 75%, ou mais de 5% dos casos que exigiam atenção sem sinalização.
- **Ao final:** ganho de tempo menor que 20%. Nesse caso, adotar o campo "assunto" no formulário com regras e encerrar o uso de IA.

Ao interromper, o atendimento volta à triagem manual, que permanece disponível durante todo o piloto.

### Condições mínimas para expansão

Dois ciclos de 4 semanas seguidos cumprindo todos os critérios, nenhuma interrupção imediata, erros sem concentração relevante em um tipo de mensagem (R7) e nova aprovação da direção e do DPO. Expandir significa mais volume ou setores; **não** significa retirar a revisão humana nem passar a responder estudantes.

## 7. O que mudaria as recomendações "não implementar"

- **Rascunho de resposta:** base oficial com responsável e data de validade, teste mostrando que o texto só usa essa base e aprovação humana antes de todo envio.
- **Envio automático:** escopo fechado e definido por escrito, respostas fixas e histórico longo de acerto. Mesmo então, avaliar primeiro uma regra sem IA.
- **Apoio a decisões:** regulamento formalizado, avaliação de viés, explicação auditável e revisão jurídica. A decisão continuaria humana.

## 8. Competências

- **C05:** seções 2 e 4 (R8, R9, R10, R14) ligam as limitações do modelo à confiabilidade.
- **C06:** as escolhas dos prompts e o efeito de cada versão estão em `prompts/` e em `testes/resultados-intermediario.md`.
- **C07:** seções 2 e 5 ligam cada conclusão aos casos.
- **C08:** seções 3 e 4.
- **C09:** seções 5 e 6, com alternativa sem IA como comparação e critério de abandono.