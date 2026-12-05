import hashlib
import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from prometheus_client import Counter, start_http_server

SUCESSOS = Counter("iot_leituras_sucesso", "Leituras processadas com sucesso")
ERROS = Counter("iot_leituras_erro", "Leituras rejeitadas ou com falha")


class Sensores(BaseHTTPRequestHandler):
    timeout = 10

    def responder(self, status):
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        self.responder(200 if self.path == "/health" else 404)

    def do_POST(self):
        if self.path != "/leituras":
            self.responder(404)
            return

        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 4096:
                self.close_connection = True
                raise ValueError("Tamanho inválido")
            leitura = json.loads(self.rfile.read(tamanho))
            temperatura = leitura["temperatura"]
            falha = leitura["falha_eletrica"]
            if type(temperatura) not in (int, float) or not -40 <= temperatura <= 200:
                raise ValueError("Temperatura inválida")
            if type(falha) is not bool:
                raise ValueError("Indicador inválido")
        except (ValueError, KeyError, TypeError, TimeoutError):
            ERROS.inc()
            self.responder(400)
            return

        # Trabalho artificial e limitado, para exercitar CPU e memória na aula.
        buffer = bytearray([1]) * (48 * 1024 * 1024)
        hashlib.pbkdf2_hmac("sha256", buffer[:32], b"mecaniqa", 450_000)
        if falha:
            ERROS.inc()
            logging.info("HTTP 500: falha elétrica simulada")
            self.responder(500)
            return

        SUCESSOS.inc()
        self.responder(200)

    def log_request(self, code="-", size="-"):
        # As métricas registram o volume sem imprimir uma linha por leitura.
        pass


class ServidorSensores(ThreadingHTTPServer):
    """Atende leituras simultâneas usando threads por requisição."""

    request_queue_size = 128
    daemon_threads = True
    block_on_close = False


def main():
    start_http_server(8000)
    logging.basicConfig(level=logging.INFO)
    logging.info("Leituras em :8080/leituras e métricas em :8000/metrics")
    ServidorSensores(("0.0.0.0", 8080), Sensores).serve_forever()


if __name__ == "__main__":
    main()
