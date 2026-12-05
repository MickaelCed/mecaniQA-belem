# Continuidade e runbooks — MecâniQA IoT

## Compromissos operacionais propostos

| Medida | Definição e meta |
| --- | --- |
| SLI | Percentual de minutos do ano em que uma sonda externa conclui uma leitura IoT válida dentro do prazo. Uma falha ou timeout torna o minuto indisponível. |
| SLO | Disponibilidade interna de 99,95% no ano, pelo SLI. |
| SLA | Disponibilidade contratual de 99,9% no ano para clientes Enterprise, pelo SLI. Em 365 dias, permite até 8 h 45 min 36 s de indisponibilidade. |
| RTO | Restabelecer o serviço de diagnósticos em até 30 minutos desde o início do incidente. |
| RPO | Perder no máximo 15 minutos de dados de diagnósticos persistidos, medidos desde o último ponto recuperável. |

O simulador deste repositório não persiste leituras. Assim, RPO é uma meta para o serviço de produção, não um resultado comprovado por este protótipo. RTO regional também exige um exercício de restauração. Uma interrupção de 45 minutos ultrapassa o RTO em 15 minutos e consome 45 minutos do orçamento anual do SLA.

## Procedimento comum

1. Registre hora de início, regra, valor, painel e pods afetados em `evidencias/`.
2. Confira a fonte Prometheus e o estado dos alvos em `http://127.0.0.1:9090/targets`. Confirme se o alerta representa uma medição real, não falta de dados.
3. Execute o runbook correspondente abaixo. Registre comando, resultado e hora de cada ação.
4. Valide a recuperação com `kubectl -n mecaniqa get pods -l app=simulador`, uma leitura válida em `POST /leituras`, os dashboards e o retorno do alerta ao estado normal.

## CPU alta

**Gatilho:** mais de 0,25 núcleo por pod na média de 1 minuto, sustentado por 60 segundos.

1. `kubectl -n mecaniqa top pods -l app=simulador` e `kubectl -n mecaniqa describe hpa simulador` mostram uso, meta e eventos de escala.
2. `kubectl -n mecaniqa get deployment simulador` e `kubectl -n mecaniqa get pods -l app=simulador -o wide` mostram réplicas desejadas, prontas e reinícios.
3. Compare o horário com o Job de carga e o painel de erros. Se for a carga planejada, espere o HPA aumentar as réplicas e observe a recuperação. Se réplicas não subirem, confira `kubectl -n mecaniqa top pods`, Metrics Server, requests e eventos do HPA.
4. Em incidente real, reduza a origem da carga anormal ou eleve a capacidade do cluster conforme o procedimento de operação. Registre a ação e confirme queda da CPU e manutenção dos sucessos.

## Memória alta

**Gatilho:** pico de memória residente acima de 40 MiB nos últimos 30 segundos, sustentado por 60 segundos.

1. `kubectl -n mecaniqa top pods -l app=simulador` e `kubectl -n mecaniqa describe pods -l app=simulador` mostram uso, limites e eventos `OOMKilled`.
2. Compare o painel de memória com carga e número de réplicas; confira `kubectl -n mecaniqa describe hpa simulador`.
3. Se houver OOM, interrompa a carga de teste com `kubectl -n mecaniqa delete job carga-iot` apenas quando esse for o Job ativo do teste, ou isole a fonte de tráfego anormal em produção. Investigue o consumo por requisição e dimensione requests e limits antes de retomar.
4. Confirme pods prontos, ausência de novos reinícios e queda da memória para a faixa normal.

## Erro na aplicação fora da meta

**Gatilho:** mais de 5% de leituras com erro, com pelo menos 10 leituras por minuto, sustentado por 60 segundos.

1. Confira a curva de erros e o volume de leituras no Prometheus. Compare com o período da carga de estresse, que gera falhas elétricas simuladas.
2. `kubectl -n mecaniqa logs -l app=simulador --prefix=true --since=5m --tail=100` mostra falhas simuladas e exceções. Examine também eventos dos pods.
3. Separe erros de entrada HTTP 400 de falhas HTTP 500 e timeouts usando os logs do cliente de carga. Corrija a origem de entradas inválidas, investigue falhas do simulador ou reduza tráfego anormal conforme a causa.
4. Envie uma leitura válida, confirme HTTP 200 e verifique se a taxa de erros volta a no máximo 5%.

## Sucesso na aplicação fora da meta

**Gatilho:** menos de 95% de leituras bem-sucedidas, com pelo menos 10 leituras por minuto, sustentado por 60 segundos.

1. Compare o painel de sucesso com o de erros. Verifique `kubectl -n mecaniqa get pods -l app=simulador` e `kubectl -n mecaniqa get endpointslices -l kubernetes.io/service-name=simulador`.
2. Se não houver endpoints prontos, examine `kubectl -n mecaniqa describe deployment simulador` e `kubectl -n mecaniqa describe pods -l app=simulador` para falha de imagem, readiness ou falta de recursos.
3. Se houver endpoints, confira `kubectl -n mecaniqa logs -l app=simulador --prefix=true --since=5m --tail=100` e os resultados do gerador de carga. Corrija a causa encontrada; se for estresse planejado, acompanhe HPA e recuperação.
4. Repita a leitura válida e confirme taxa de sucesso de pelo menos 95%, pods prontos e alerta normalizado.

## Registro de encerramento

Registre início, detecção, causa, mitigação, recuperação, impacto no SLI/SLA, evidências dos dashboards e HPA, e ações preventivas. Mantenha logs e capturas do teste no diretório `evidencias/`, sem substituir evidência real por estimativas.

## Exercício executado nesta entrega

Em 04/12/2026 foi excluído um pod do `Deployment/simulador`. O Deployment criou o pod substituto, os endpoints voltaram a incluir dois pods prontos e `GET /health` retornou HTTP 200 em **32,34 s**, conforme `evidencias/07-incidente-rto.log`. Esse resultado fica abaixo do RTO definido de 30 minutos. O RPO continua não medido: não há armazenamento persistente nem dados recuperáveis no simulador.
