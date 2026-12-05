# MecâniQA - equipe Belém

Repositório das atividades do programa de trainee MecâniQA Automotive Tech.

## Equipe

- Érica Araujo de Jesus
- Mickael Cedraz Alencar
- Monyc Luisa Almeida de Cerqueira
- Nalbert de Souza Santana
- Pedro César Paixão de Jesus
- Rafael Santos da Silva

## OAT 1 - Docker, Compose e Kubernetes

A base da OAT 1 permanece na raiz do repositório. Ela organiza uma aplicação Java 17 com Maven e prepara a infraestrutura local e Kubernetes:

| Parte | Arquivos | O que está preparado |
| --- | --- | --- |
| Aplicação Java | `src/main/java/com/mecaniqa/Application.java`, `pom.xml` | Classe principal Java 17, compilação Maven e processo da API. |
| Imagem Docker | `Dockerfile` | Imagem Maven/Eclipse Temurin 17, compilação do projeto e inicialização da classe principal. |
| Ambiente local | `docker-compose.yml` | Serviços `api`, MySQL 8.0 e Redis 7; volume `mysql_data` para os dados do MySQL. |
| Kubernetes | `k8s/*-deployment.yaml`, `k8s/*-service.yaml` | Deployments e Services para API, MySQL e Redis. |
| Persistência | `k8s/mysql-pvc.yaml` | PVC de 1 GiB, `ReadWriteOnce`, montado no MySQL. |

O material de referência da etapa está em [mecaniQA_oat1_belém.pdf](mecaniQA_oat1_belém.pdf). A OAT 1 é a base de conteinerização e infraestrutura; a OAT 2, em [`oat2/`](oat2/), adiciona o simulador IoT, observabilidade, alertas, HPA e continuidade.

## OAT 2 - Computação em Nuvem

A entrega **Monitorando a Continuidade** está em [`oat2/`](oat2/). Ela contém o simulador IoT instrumentado, Prometheus, Grafana, quatro dashboards, quatro alertas, HPA, gerador de carga, runbooks e a pasta de evidências. Consulte o [README da OAT 2](oat2/README.md) para subir o projeto e localizar os resultados.
