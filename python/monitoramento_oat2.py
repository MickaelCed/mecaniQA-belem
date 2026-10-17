import time
import random
import psutil
from prometheus_client import Gauge, Counter, CollectorRegistry, push_to_gateway

# Registro das métricas
REGISTRO = CollectorRegistry()

# Métrica de uso da CPU
CPU_USO = Gauge(
    "mecaniqa_cpu_uso_percentual",
    "Percentual de uso da CPU",
    registry=REGISTRO
)

# Métrica de uso da memória
MEMORIA_USO = Gauge(
    "mecaniqa_memoria_uso_percentual",
    "Percentual de uso da memória",
    registry=REGISTRO
)

# Contador de leituras com sucesso
LEITURAS_SUCESSO = Counter(
    "mecaniqa_leituras_sucesso_total",
    "Total de leituras realizadas com sucesso",
    registry=REGISTRO
)

# Contador de erros nas leituras
LEITURAS_ERRO = Counter(
    "mecaniqa_leituras_erro_total",
    "Total de erros nas leituras",
    registry=REGISTRO
)


def simular_leitura():
    # Simula uma leitura com chance de erro
    if random.random() < 0.10:
        raise RuntimeError("Falha simulada na leitura")

    return round(random.uniform(19.0, 27.0), 2)


if __name__ == "__main__":
    print("Monitoramento OAT 2 iniciado.")

    try:
        while True:
            # Atualiza CPU e memória
            CPU_USO.set(psutil.cpu_percent())
            MEMORIA_USO.set(psutil.virtual_memory().percent)

            # Faz duas leituras dos sensores
            for sensor in range(2):
                try:
                    temperatura = simular_leitura()
                    LEITURAS_SUCESSO.inc()
                    print(f"Sensor {sensor + 1}: {temperatura} °C")

                except RuntimeError as erro:
                    LEITURAS_ERRO.inc()
                    print(f"Erro no sensor {sensor + 1}: {erro}")

            # Envia as métricas para o Pushgateway
            push_to_gateway(
                "localhost:9091",
                job="mecaniqa_oat2",
                registry=REGISTRO
            )

            time.sleep(3)

    except KeyboardInterrupt:
        print("Monitoramento encerrado.")