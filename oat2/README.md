# MecâniQA Belém - OAT 2: Monitorando a Continuidade

## Objetivo

A OAT 2 transforma o simulador de leituras IoT da MecâniQA em uma aplicação observável e escalável. O simulador recebe leituras de temperatura e falha elétrica em `POST /leituras`, expõe métricas Prometheus em `/metrics` e responde a `/health`. O Kubernetes mantém os pods, o HPA aumenta ou reduz as réplicas conforme CPU e memória, o Prometheus coleta as séries temporais e o Grafana exibe quatro painéis e mantém quatro regras de alerta.

O fluxo é: **carga IoT -> simulador -> métricas -> Prometheus -> Grafana/alertas**; o HPA usa as métricas de recursos do Kubernetes para escalar o Deployment do simulador.

## Conferência com a apresentação já submetida

Os slides foram usados somente como referência; o PDF não foi alterado. A arquitetura, os nomes das métricas, os quatro dashboards, os quatro limiares, o `for` de 60 segundos, o HPA de 1 a 5 réplicas com meta de 65%, as requests de 100m/96Mi e as metas SLO/SLA/RTO/RPO correspondem ao código e aos manifestos atuais.

| Afirmação dos slides | Verificação nesta execução |
| --- | --- |
| Prometheus coleta cada pod a cada 5 s | Confirmado em `01-targets-prometheus.json`: target `simulador`, `/metrics`, intervalo de 5 s e `health: up`. |
| HPA escala durante 24 clientes por 4 min | Reproduzido no Job `carga-slides`: 1→4→5 réplicas; eventos em `08-hpa-slides-describe.log`. |
| Os quatro alertas entram em Firing | Reproduzido simultaneamente às 22:37:30 em `08-comparacao-slides.jsonl`: CPU, Memória, Erro e Sucesso com `state: firing`. Depois todos retornaram a `inactive`. |
| Resultado funcional de 90 leituras (80/10) e pico de 50 (40 sucessos) | Reproduzido separadamente por `teste_funcional.py`: `10-teste-funcional-90.log` registrou 80 HTTP 200 e 10 HTTP 500; `11-teste-pico-50.log` registrou 40 HTTP 200 e 10 HTTP 500. O Job de cluster é outro cenário: 576 HTTP 200, 146 HTTP 500 e 225 `timeout/conexao`, diferença esperada pelo volume, concorrência, escalonamento e saturação transitória. |
| Validação no cluster pendente | Superada nesta entrega: há logs, estados de alertas, eventos do HPA e captura de dashboards em `evidencias/`. |

As mudanças que aproximaram o comportamento real do que os slides descrevem foram: servidor HTTP concorrente (`ThreadingHTTPServer`), prontidão verificando `/health`, tratamento de `RemoteDisconnected` no gerador de carga, comportamento explícito de escala do HPA e intervalo de avaliação do Grafana compatível com o scheduler de 10 s. Os slides permanecem intactos.

## Estrutura da entrega

| Caminho | Finalidade |
| --- | --- |
| `simulador.py` | API HTTP concorrente, `/health`, `/leituras` e `/metrics`. |
| `carga.py` | Carga normal ou estresse com clientes concorrentes. |
| `teste_funcional.py` | Ensaio determinístico de 90 leituras (80 sucessos e 10 falhas), separado do estresse. |
| `Dockerfile` e `requirements.txt` | Imagem reproduzível do simulador e cliente de carga. |
| `k8s/` | Namespace, Deployment/Services, Prometheus, Grafana, HPA, Job e provisionamento. |
| `k8s/grafana/dashboards/` | Exatamente quatro dashboards: CPU, Memória, Erro e Sucesso. |
| `k8s/grafana/alertas.yaml` | Quatro regras: CPU, Memória, Erro e Sucesso. |
| `01_*.ipynb` a `04_*.ipynb` | Roteiro executável das quatro sessões da OAT 2. |
| `RUNBOOKS.md` | SLA, SLO, SLI, RTO, RPO e troubleshooting dos quatro alarmes. |
| `MecaniQA-OAT2-Belem-Apresentacao.pdf` | Cópia local da apresentação já submetida, mantida como referência da entrega técnica. |
| `evidencias/` | Logs, saídas de comandos e capturas reais identificadas por requisito. |

## Pré-requisitos verificados

- Docker Desktop com Kubernetes habilitado, ou Minikube com Docker.
- `kubectl` configurado para o cluster local.
- Metrics Server instalado e respondendo a `kubectl top pods`.
- Python 3.12 e Jupyter para os notebooks.

### Ambiente usado nesta validação

Foi usado o perfil Minikube `mecaniqa-oat2` com driver Docker, Kubernetes v1.37.0, 4 CPUs e 4 GiB. O Metrics Server foi habilitado e respondeu a `kubectl top`; o Docker Desktop Engine forneceu o runtime. Os comandos efetivamente usados para preparar esse ambiente foram:

```powershell
minikube start --profile mecaniqa-oat2 --driver=docker --cpus=4 --memory=4096 --disk-size=20g
minikube addons enable metrics-server --profile mecaniqa-oat2
kubectl config use-context mecaniqa-oat2
```

Antes do deploy, confirme:

```powershell
docker info
kubectl config current-context
kubectl get nodes
kubectl top nodes
```

O último comando precisa retornar métricas. Sem Metrics Server, o Deployment sobe, mas o HPA não consegue calcular CPU/memória.

## Subir a stack

No PowerShell, a partir desta pasta `oat2`:

```powershell
docker build -t mecaniqa-iot:oat2 .
minikube image load mecaniqa-iot:oat2 --profile mecaniqa-oat2
kubectl apply -k k8s
kubectl -n mecaniqa rollout status deployment/simulador --timeout=180s
kubectl -n mecaniqa rollout status deployment/prometheus --timeout=180s
kubectl -n mecaniqa rollout status deployment/grafana --timeout=180s
kubectl -n mecaniqa get pods -o wide
kubectl -n mecaniqa get hpa simulador
```

Para Minikube, o comando validado foi `docker build` seguido de `minikube image load`; mantenha `imagePullPolicy: IfNotPresent`. Alternativamente, `minikube image build -t mecaniqa-iot:oat2 .` também constrói diretamente no daemon do cluster. Para Docker Desktop Kubernetes, `docker build` disponibiliza a imagem ao cluster local.

Encaminhe os serviços em terminais separados:

```powershell
kubectl -n mecaniqa port-forward svc/simulador 8081:8080
kubectl -n mecaniqa port-forward svc/prometheus 9090:9090
kubectl -n mecaniqa port-forward svc/grafana 3000:3000
```

Valide o simulador e a coleta:

```powershell
Invoke-WebRequest http://127.0.0.1:8081/health
Invoke-WebRequest http://127.0.0.1:9090/-/ready
Invoke-WebRequest http://127.0.0.1:3000/api/health
Invoke-WebRequest http://127.0.0.1:9090/api/v1/targets
```

O alvo `simulador` deve aparecer com `health: "up"`. No Grafana, acesse `http://127.0.0.1:3000` (primeiro acesso padrão `admin/admin`, trocando a senha), abra a pasta **MecaniQA** e confira os quatro dashboards provisionados. Envie leituras para preencher os gráficos:

```powershell
$body = '{"temperatura":90,"falha_eletrica":false}'
Invoke-WebRequest http://127.0.0.1:8081/leituras -Method Post -ContentType 'application/json' -Body $body
```

Para reproduzir separadamente o teste funcional dos slides, mantenha o port-forward do simulador ativo e execute na pasta `oat2`:

```powershell
python teste_funcional.py
```

O resultado esperado é `{"200": 80, "500": 10, "total": 90, ...}`. O script não participa do Job de estresse e permite repetir o ensaio com `--sucessos` e `--falhas` diferentes.

## Teste de carga, HPA e alertas

O HPA mantém de 1 a 5 réplicas, mira 65% das requests de CPU e memória e reduz réplicas após uma janela de estabilização de 60 segundos. O Job de estresse envia 24 clientes por quatro minutos e simula uma falha elétrica em uma a cada cinco leituras:

```powershell
kubectl -n mecaniqa get hpa simulador -w
kubectl -n mecaniqa apply -f k8s/carga.yaml
kubectl -n mecaniqa get pods -l app=simulador -w
kubectl -n mecaniqa describe hpa simulador
kubectl -n mecaniqa logs job/carga-iot
```

No Grafana, abra **Alerting > Alert rules**. As regras são avaliadas a cada 10 segundos e permanecem em disparo por 60 segundos:

| Regra | Condição | Evidência esperada |
| --- | --- | --- |
| CPU alta | Mais de 0,25 núcleo por pod | Uso no painel, `currentReplicas`/`desiredReplicas` e evento do HPA. |
| Memória alta | Pico residente acima de 40 MiB | Painel de memória e série do processo acima do limite. |
| Erro fora da meta | Mais de 5%, com pelo menos 10 leituras/minuto | Regra em `Firing`, painel de erro e respostas 500. |
| Sucesso fora da meta | Menos de 95%, com pelo menos 10 leituras/minuto | Regra em `Firing`, painel de sucesso e recuperação posterior. |

Depois do Job, aguarde a janela de estabilização e registre as réplicas de volta para 1, os alertas em `Normal` e os eventos do HPA. Não declare o teste comprovado sem os arquivos correspondentes em `evidencias/`.

## Incidente e continuidade

Execute os procedimentos de [RUNBOOKS.md](RUNBOOKS.md) para CPU, memória, erro e sucesso. Registre início, diagnóstico, ação, recuperação e o tempo observado. O documento adota SLA de 99,9%, SLO interno de 99,95%, RTO de 30 minutos e RPO de 15 minutos. O simulador não persiste leituras; portanto, o RPO é uma meta documentada, e não uma recuperação comprovada, até que um armazenamento persistente seja conectado.

## Evidências

As evidências reais estão em [evidencias/](evidencias/). A captura `02-grafana-dashboards.png` mostra os quatro dashboards provisionados e `02-cpu-dashboard.png` mostra séries dos pods no painel CPU. Os arquivos JSON/JSONL preservam as respostas das APIs e a série temporal do HPA; os `.log` preservam os comandos e saídas. A observação de disparo do Grafana foi registrada em `05-alertas-firing-observado.txt` e a normalização em `06-alertas-normal.metrics.txt`.

![Pasta MecaniQA com os quatro dashboards](evidencias/02-grafana-dashboards.png)

*Figura 1 — a pasta do Grafana exibe CPU, Erro na aplicação, Memória e Sucesso na aplicação.*

![Dashboard CPU com séries dos pods](evidencias/02-cpu-dashboard.png)

*Figura 2 — painel CPU consultando as séries reais dos pods do simulador.*

## Matriz do barema atualizado

| Critério | Arquivo/seção que atende | Status de comprovação |
| --- | --- | --- |
| Organização do repositório, README e membros | Raiz do repositório e este README | Comprovado. |
| Legibilidade de Dockerfile e YAML | `Dockerfile`, `k8s/*.yaml`, `k8s/grafana/*.yaml` | Comprovado por leitura e `kubectl kustomize k8s`. |
| Simulador instrumentado | `simulador.py`, `requirements.txt`, `01-metricas-reais.json` | Comprovado: `/metrics`, `/health`, concorrência local e séries reais no Prometheus. |
| Prometheus e Grafana funcionais | `01-targets-prometheus.json`, `00-pods-prontos.log` | Comprovado no Minikube: target `simulador` `up`, Grafana e Prometheus prontos. |
| Quatro dashboards | `02-grafana-dashboards.png`, `02-cpu-dashboard.png`, `02-grafana-dashboards.json` | Comprovado: quatro dashboards visíveis e painel CPU com pods. |
| Quatro alarmes ativos | `08-comparacao-slides.jsonl`, `09-recuperacao-slides.jsonl`, `k8s/grafana/alertas.yaml` | Comprovado: os quatro estados ficaram `firing` na mesma janela e depois retornaram a `inactive`. |
| HPA CPU/memória | `08-comparacao-slides.jsonl`, `08-hpa-slides-describe.log`, `09-recuperacao-slides.jsonl` | Comprovado: 1→4→5 réplicas sob carga e retorno a 1 após normalização; Metrics Server respondeu. |
| Evidências do estresse | `08-carga-slides.log`, `08-comparacao-slides.jsonl` | Comprovado no cenário dos slides: 576 respostas 200, 146 respostas 500 e 225 desconexões tratadas. |
| Documento SLA/SLO/SLI/RTO/RPO | `RUNBOOKS.md` | Comprovado como definição formal; RPO é meta documentada, não recuperação medida, pois o simulador não persiste dados. |
| Runbooks dos quatro alarmes | `RUNBOOKS.md`, `07-incidente-rto.log` | Comprovado: quatro procedimentos e incidente de exclusão de pod executado; recuperação observada em 32,34 s, dentro do RTO de 30 min. |
