from email import encoders
from email.mime.base import MIMEBase
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import pandas as pd
from credentials import USER_EMAIL, PASSWORD
    
def send_email(server, receivers, sender, subject, message):
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['Subject'] = subject
        msg['To'] = receivers[0]
        if len(receivers) > 1:
             msg['Cc'] = ', '.join(receivers[1:])
        msg.attach(MIMEText(message))

        # Añadir PDF adjunto
        with open('selena-ferrando-serra-cv-practicas.pdf', 'rb') as archivo:
            # Creamos la base del adjunto
            adjunto = MIMEBase("application", "octet-stream")
            adjunto.set_payload(archivo.read())
        
        # Codificamos en base64 para el envío
        encoders.encode_base64(adjunto)
        
        # Añadimos la cabecera con el nombre que verá el reclutador
        adjunto.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename('selena-ferrando-serra-cv-practicas.pdf')}",
        )
        msg.attach(adjunto)

        server.sendmail(USER_EMAIL, receivers, msg.as_string())

# Leer y agrupar empresas
if __name__ == '__main__':
    data = pd.read_csv('emails.csv', delimiter=';')
    empresas_agrupadas = data.groupby('nombre')['email'].apply(list).to_dict()
    print(empresas_agrupadas)

# Conectarse al servidor y enviar correos
with smtplib.SMTP('smtp.gmail.com', 587) as server:
    server.starttls()
    server.login(USER_EMAIL, PASSWORD)

    for nombre, lista_emails in empresas_agrupadas.items():
        try:
            send_email(
                server = server,
                receivers = lista_emails,
                sender = USER_EMAIL,
                subject = "Autocandidatura Prácticas CFGS DAM Asturias - Selena Ferrando",
                message = f"Buenos días,\n\nMi nombre es Selena y me pongo en contacto porque estoy cursando el segundo año del CFGS Desarrollo de Aplicaciones Multiplataforma y me encantaría hacer mis prácticas FCT en {nombre} Asturias este año. Cuento con disponibilidad para incorporarme a partir de finales de febrero.\n\nAdemás de ser estudiante de DAM, lo que considero que diferencia mi candidatura es la combinación de mi experiencia previa en consultoría y control de calidad con mis recientes conocimientos de desarrollo de aplicaciones, lo que estoy convencida de que puede aportar una visión diferente y útil al equipo.\n\nAdjunto mi currículum para que se pueda valorar mi candidatura. Si mi perfil encaja y hay disponibilidad de plazas, estaré encantada de ampliar información en una entrevista.\nAgradecería que hiciesen llegar este correo a la persona encargada de estos procesos.\n\nMuchas gracias por vuestro tiempo.\n\nUn saludo,\nSelena."
            )
            print(f"Mensaje enviado a {nombre}: {', '.join(lista_emails)}")
        except smtplib.SMTPException as e:
             print(f"ERROR SMTP enviando email a {nombre}: {e}")
             continue
        except Exception as e:
             print(f"Error inesperado con {nombre}: {type(e).__name__} - {e}")
             continue
    print("--- Proceso finalizado ---")