"""Executa o ensaio funcional de leituras apresentado nos slides."""

import argparse
import json
import os
import time
from collections import Counter
from http.client import RemoteDisconnected
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def executar(url, sucessos, falhas, timeout):
    resultados = Counter()
    inicio = time.perf_counter()
    for falha_eletrica in [False] * sucessos + [True] * falhas:
        payload = json.dumps({
            "temperatura": 90,
            "falha_eletrica": falha_eletrica,
        }).encode()
        requisicao = Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urlopen(requisicao, timeout=timeout) as resposta:
                resultados[str(resposta.status)] += 1
        except HTTPError as erro:
            resultados[str(erro.code)] += 1
        except (URLError, RemoteDisconnected, ConnectionResetError, TimeoutError):
            resultados["timeout/conexao"] += 1
    resultados["total"] = sucessos + falhas
    resultados["duracao_segundos"] = round(time.perf_counter() - inicio, 2)
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url",
        default=os.getenv("IOT_URL", "http://127.0.0.1:8081/leituras"),
    )
    parser.add_argument("--sucessos", type=int, default=80)
    parser.add_argument("--falhas", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=12)
    args = parser.parse_args()
    resultado = executar(args.url, args.sucessos, args.falhas, args.timeout)
    print(json.dumps(dict(resultado), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
