import os
import smtplib
import requests
from email.message import EmailMessage

SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
GMX_EMAIL = os.environ["GMX_EMAIL"]
GMX_PASSWORD = os.environ["GMX_PASSWORD"]

headers = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
}

# Ejecución única de recuperación de avisos perdidos.\n# Obras que quedaron registradas en noviembre sin que se enviaran sus avisos.
OBRAS = [
    ("MAGO CLIFF", "https://culturagetafe.sacatuentrada.es/es/entradas/mago-cliff"),
    ("RULO", "https://culturagetafe.sacatuentrada.es/es/entradas/rulo"),
    ("PEPITA GRILLO", "https://culturagetafe.sacatuentrada.es/es/entradas/pepita-grillo-1"),
    ("TRASH 2", "https://culturagetafe.sacatuentrada.es/es/entradas/trash-2-1"),
    ("HAY UN GALLO EN TU TEJADO", "https://culturagetafe.sacatuentrada.es/es/entradas/hay-un-gallo-en-tu-tejado-3"),
    ("BOOST", "https://culturagetafe.sacatuentrada.es/es/entradas/boost-1"),
    ("BOBO", "https://culturagetafe.sacatuentrada.es/es/entradas/bobo-3"),
    ("JUGAR Y CANTAR TODO ES EMPEZAR", "https://culturagetafe.sacatuentrada.es/es/entradas/jugar-y-cantar-todo-es-empezar"),
    ("LA MAESTRA", "https://culturagetafe.sacatuentrada.es/es/entradas/la-maestra-2"),
]

def main():
    response = requests.get(
        f"{SUPABASE_URL}/rest/v1/destinatarios",
        headers=headers,
        params={"select": "correo,webs!inner(activa)", "webs.activa": "eq.true"},
        timeout=30,
    )
    response.raise_for_status()
    recipients = sorted({
        row.get("correo", "").strip()
        for row in response.json()
        if row.get("correo", "").strip()
    })
    if not recipients:
        raise RuntimeError("No hay destinatarios activos en Supabase.")

    lines = [
        "Hola:",
        "",
        "Te enviamos este resumen de obras de Cultura Getafe que se publicaron "
        "y quedaron registradas en el sistema, pero cuyos avisos no llegaron a enviarse.",
        "",
        "OBRAS Y ENLACES:",
        "",
    ]
    for index, (title, url) in enumerate(OBRAS, 1):
        lines.extend([f"{index}. {title}", url, ""])
    lines.extend([
        "Este es un único correo de recuperación. Los avisos automáticos continúan "
        "funcionando con normalidad.",
        "",
        "Aviso de entradas de Cultura Getafe",
    ])
    body = "\n".join(lines)

    with smtplib.SMTP("mail.gmx.es", 587, timeout=30) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.ehlo()
        smtp.login(GMX_EMAIL, GMX_PASSWORD)
        for recipient in recipients:
            msg = EmailMessage()
            msg["From"] = GMX_EMAIL
            msg["To"] = recipient
            msg["Subject"] = "Resumen de 9 obras de Cultura Getafe sin aviso"
            msg.set_content(body)
            smtp.send_message(msg)
            print(f"[RESUMEN ENVIADO] {recipient}: {len(OBRAS)} obras")

    print(f"[FIN] Resumen enviado a {len(recipients)} destinatarios.")

if __name__ == "__main__":
    main()
