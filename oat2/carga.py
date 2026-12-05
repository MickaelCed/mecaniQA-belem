import argparse
from http.client import RemoteDisconnected
import json
import os
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = os.getenv("IOT_URL", "http://simulador:8080/leituras")


def enviar(ate, modo):
    resultados = Counter()
    indice = 0
    while time.monotonic() < ate:
        dados = {
            "temperatura": 85 + indice % 20,
            "falha_eletrica": modo == "estresse" and indice % 5 == 0,
        }
        req = Request(URL, data=json.dumps(dados).encode(),
                      headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=12) as resposta:
                resultados[resposta.status] += 1
        except HTTPError as erro:
            resultados[erro.code] += 1
        except (URLError, RemoteDisconnected, ConnectionResetError, TimeoutError):
            resultados["timeout/conexao"] += 1
        indice += 1
        if modo == "normal":
            time.sleep(3)
    return resultados


def executar_carga(modo, segundos):
    trabalhadores = 1 if modo == "normal" else 24
    ate = time.monotonic() + segundos
    total = Counter()
    with ThreadPoolExecutor(max_workers=trabalhadores) as executor:
        tarefas = [executor.submit(enviar, ate, modo) for _ in range(trabalhadores)]
        for tarefa in tarefas:
            total.update(tarefa.result())
    return total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("modo", choices=["normal", "estresse"])
    parser.add_argument("segundos", type=int, choices=range(1, 601), metavar="SEGUNDOS")
    args = parser.parse_args()
    total = executar_carga(args.modo, args.segundos)
    print(json.dumps({str(status): valor for status, valor in total.items()}), flush=True)


if __name__ == "__main__":
    main()
