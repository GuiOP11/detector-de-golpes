"""Regras locais: analisam o texto sem abrir links e sem usar IA."""
import ipaddress
import re
from urllib.parse import urlparse

ENCURTADORES = {"bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "t.co"}


def analisar_links(texto):
    alertas = []
    for link in re.findall(r"(?:https?://|www\.)\S+", texto, re.IGNORECASE):
        try:
            url = urlparse(link if "://" in link else "https://" + link)
            dominio = (url.hostname or "").removeprefix("www.")
        except ValueError:
            alertas.append("Link com formato estranho")
            continue
        if url.scheme == "http":
            alertas.append("Link sem HTTPS")
        if dominio in ENCURTADORES:
            alertas.append("Link encurtado, que esconde o destino")
        if "@" in url.netloc:
            alertas.append("Link com @, que pode disfarçar o destino")
        if "xn--" in dominio:
            alertas.append("Domínio que pode imitar outro site")
        try:
            ipaddress.ip_address(dominio)
            alertas.append("Link usa número de IP em vez de nome")
        except ValueError:
            pass
    return list(dict.fromkeys(alertas))


def mascarar_dados(texto):
    """Esconde CPF, cartão, e-mail e telefone antes de enviar à IA."""
    padroes = [
        (r"\b\d{3}\.?\d{3}\.?\d{3}-\d{2}\b", "[CPF]"),
        (r"\b(?:\d{4}[ -]?){3}\d{4}\b", "[CARTÃO]"),
        (r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", "[E-MAIL]"),
        (r"(?<![\w/=])(?:\+55\s?)?\(?\d{2}\)?\s?9\d{4}-?\d{4}\b", "[TELEFONE]"),
    ]
    for padrao, marca in padroes:
        texto = re.sub(padrao, marca, texto)
    return texto
