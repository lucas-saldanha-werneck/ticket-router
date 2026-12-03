"""Keyword rules per queue. Weights are small integers; edit them and re-run the evaluation."""

RULES = {
    "dlp": {
        "dlp": 3, "vazamento": 3, "dado sensivel": 3, "dados sensiveis": 3, "cpf": 2,
        "cartao": 2, "classificacao": 2, "anexo": 1, "pen drive": 2, "usb": 2,
        "exfiltracao": 3, "upload": 1, "confidencial": 2, "email externo": 2,
    },
    "proxy": {
        "proxy": 3, "site bloqueado": 3, "categoria": 2, "liberar site": 3,
        "liberar acesso ao site": 3, "navegacao": 2, "url": 1, "certificado ssl": 2,
        "pac": 1, "whitelist": 1, "dominio": 1,
    },
    "firewall": {
        "firewall": 3, "porta": 2, "regra": 1, "vpn": 2, "ip": 1, "acl": 3,
        "liberar porta": 3, "nat": 2, "segmentacao": 2, "trafego": 1, "vlan": 2,
        "timeout de conexao": 2,
    },
    "edr": {
        "edr": 3, "antivirus": 2, "malware": 3, "ransomware": 3, "quarentena": 3,
        "agente": 1, "endpoint": 2, "processo suspeito": 3, "isolar maquina": 3,
        "isolamento": 2, "deteccao": 2, "hash": 1, "notebook infectado": 3,
    },
}

DEFAULT_QUEUE = "other"
# Below this score the ticket goes to a human, even if one queue leads.
MIN_SCORE = 3
# If the second queue scores at least this fraction of the first, it is a tie.
TIE_RATIO = 0.75
