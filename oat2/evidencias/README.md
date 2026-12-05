# Evidências da OAT 2

Esta pasta deve conter somente saídas e capturas produzidas durante a execução real no cluster. Não foram criados números ou imagens artificiais.

| Requisito | Evidência real | Estado |
| --- | --- | --- |
| Prometheus coletando | [`01-targets-prometheus.json`](01-targets-prometheus.json), [`01-metricas-reais.json`](01-metricas-reais.json) | Comprovado no cluster. |
| Quatro dashboards com dados | [`02-grafana-dashboards.png`](02-grafana-dashboards.png), [`02-cpu-dashboard.png`](02-cpu-dashboard.png), [`02-grafana-dashboards.json`](02-grafana-dashboards.json) | Comprovado no Grafana. |
| Réplicas antes da carga | [`03-hpa-antes.json`](03-hpa-antes.json), [`03-replicas-antes.log`](03-replicas-antes.log) | Comprovado: 1 réplica. |
| Escala e eventos durante carga | [`04-carga-estresse.log`](04-carga-estresse.log), [`04-hpa-estresse.jsonl`](04-hpa-estresse.jsonl), [`04-hpa-events.log`](04-hpa-events.log) | Comprovado: 1→4→5. |
| Quatro alertas em disparo | [`05-alertas-regras.jsonl`](05-alertas-regras.jsonl), [`05-alertas-firing-observado.txt`](05-alertas-firing-observado.txt), [`05-alertas-transicao.jsonl`](05-alertas-transicao.jsonl) | Comprovado: estados `Alerting`/`Pending` por regra e contador agregado de firing. |
| Normalização após carga | [`06-hpa-normalizacao-final.jsonl`](06-hpa-normalizacao-final.jsonl), [`06-hpa-depois-normal.yaml`](06-hpa-depois-normal.yaml), [`06-alertas-regras-normal.json`](06-alertas-regras-normal.json), [`06-alertas-normal.metrics.txt`](06-alertas-normal.metrics.txt) | Comprovado: quatro regras `inactive`, `alerting=0` e HPA voltou a 1 réplica. |
| Incidente e RTO observado | [`07-incidente-rto.log`](07-incidente-rto.log) | Comprovado no segundo ensaio: 32,34 s. |
| Repetição do cenário dos slides | [`08-carga-slides.log`](08-carga-slides.log), [`08-comparacao-slides.jsonl`](08-comparacao-slides.jsonl), [`08-hpa-slides-describe.log`](08-hpa-slides-describe.log) | Comprovado: 4 minutos, 24 clientes, HPA 1→5 e os quatro alertas em `firing`. |
| Recuperação do cenário dos slides | [`09-recuperacao-slides.jsonl`](09-recuperacao-slides.jsonl), [`09-hpa-depois-slides.log`](09-hpa-depois-slides.log) | Comprovado: quatro regras `inactive` e HPA em 1 réplica. |
| Teste funcional de 90 leituras | [`10-teste-funcional-90.log`](10-teste-funcional-90.log) | Comprovado separadamente: 80 HTTP 200 e 10 HTTP 500. |
| Pico funcional de 50 leituras | [`11-teste-pico-50.log`](11-teste-pico-50.log) | Comprovado separadamente: 40 HTTP 200 e 10 HTTP 500. |
| Revisão final | [`12-revisao-final.log`](12-revisao-final.log) | Notebooks, testes funcionais, endpoints e estado final do HPA registrados. |

Cada arquivo deve ser acompanhado de data/hora, comando ou tela que o produziu e do critério do barema que comprova.

