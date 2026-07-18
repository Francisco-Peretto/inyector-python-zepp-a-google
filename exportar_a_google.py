import os
import datetime
import pandas as pd
import glob
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Definimos el alcance oficial estricto para escribir peso en Google Fit
SCOPES = ['https://www.googleapis.com/auth/fitness.body.write']
ARCHIVO_CREDENTIALS = 'client_secret.json'
ARCHIVO_TOKEN = 'token.json'

def buscar_archivo_datos():
    """Busca dinámicamente el archivo CSV de composición corporal en la carpeta."""
    # Prioriza archivos que contengan la palabra 'BODY' en su nombre
    archivos_body = glob.glob("*BODY*.csv")
    if archivos_body:
        return archivos_body[0]

    # Si no encuentra ninguno con 'BODY', toma el primer CSV que haya
    todos_los_csv = glob.glob("*.csv")
    if todos_los_csv:
        return todos_los_csv[0]

    return None

ARCHIVO_CSV = buscar_archivo_datos()

# ID Único de nuestra propia Fuente de Datos para evitar el error 403 Forbidden
DATA_SOURCE_ID = "raw:com.google.weight:405375324054:Inyector Local Zepp"

def garantizar_autenticacion():
    """Verifica si existe el token local, sino abre el navegador para generarlo."""
    creds = None
    if os.path.exists(ARCHIVO_TOKEN):
        creds = Credentials.from_authorized_user_file(ARCHIVO_TOKEN, SCOPES)

    if not creds or not creds.valid:
        if not os.path.exists(ARCHIVO_CREDENTIALS):
            raise FileNotFoundError(f"Error crítico: No se encuentra '{ARCHIVO_CREDENTIALS}' en la carpeta.")

        print("Iniciando autenticación. Se abrirá el navegador web...")
        flow = InstalledAppFlow.from_client_secrets_file(ARCHIVO_CREDENTIALS, SCOPES)
        creds = flow.run_local_server(port=0)

        with open(ARCHIVO_TOKEN, 'w') as token_file:
            token_file.write(creds.to_json())
        print("¡Token de acceso generado y guardado con éxito!")

    return creds

def garantizar_fuente_datos(fitness_service):
    """Crea y registra la fuente de datos propia en el servidor de Google si no existe."""
    body_source = {
        "dataStreamId": DATA_SOURCE_ID,
        "dataStreamName": "Inyector Local Zepp",
        "type": "raw",
        "dataType": {
            "name": "com.google.weight",
            "field": [{"name": "weight", "format": "floatPoint"}]
        },
        "application": {
            "name": "InyectorPeso"
        }
    }
    try:
        # Intentamos crear la fuente de datos propia en tu perfil de Google
        fitness_service.users().dataSources().create(userId="me", body=body_source).execute()
        print("¡Fuente de datos personalizada registrada con éxito en los servidores de Google!")
    except Exception as e:
        # Si ya existía de un intento previo, capturamos el error de duplicado de forma segura
        if "already exists" in str(e).lower() or "409" in str(e):
            print("La fuente de datos personalizada ya se encontraba registrada.")
        else:
            print(f"Aviso en registro de fuente: {e}")

def inyectar_historial_peso():
    """Lee tu CSV de Zepp e inyecta las filas automáticamente usando la fuente propia."""
    try:
        creds = garantizar_autenticacion()
        fitness_service = build('fitness', 'v1', credentials=creds)
        # Registramos nuestra fuente antes de empezar el bucle de inserción
        garantizar_fuente_datos(fitness_service)
    except Exception as e:
        print(f"Error durante el proceso de inicialización: {e}")
        return

    if not ARCHIVO_CSV or not os.path.exists(ARCHIVO_CSV):
        print(f"[ERROR] No se encuentra el archivo de datos .csv en la carpeta.")
        return

    df = pd.read_csv(ARCHIVO_CSV)

    COLUMNA_FECHA = 'timestamp' if 'timestamp' in df.columns else ('time' if 'time' in df.columns else 'fecha')
    COLUMNA_PESO = 'weight' if 'weight' in df.columns else 'peso'

    print(f"\nIniciando la inyección masiva desde {ARCHIVO_CSV} hacia tu canal privado...")

    for index, row in df.iterrows():
        try:
            # Convertimos la fecha del registro a nanosegundos (estándar requerido por Google)
            fecha_dt = pd.to_datetime(row[COLUMNA_FECHA])
            nanosegundos = int(fecha_dt.timestamp() * 1e9)
            peso_valor = float(row[COLUMNA_PESO])

            # Construcción del punto de datos usando nuestro nuevo DATA_SOURCE_ID autorizado
            data_point = {
                "dataSourceId": DATA_SOURCE_ID,
                "dataTypeName": "com.google.weight",
                "startTimeNanos": nanosegundos,
                "endTimeNanos": nanosegundos,
                "value": [{"fpVal": peso_valor}]
            }

            dataset_id = f"{nanosegundos}-{nanosegundos}"
            fitness_service.users().dataSources().datasets().patch(
                userId="me",
                dataSourceId=DATA_SOURCE_ID,
                datasetId=dataset_id,
                body={
                    "dataSourceId": DATA_SOURCE_ID,
                    "minStartTimeNs": nanosegundos,
                    "maxEndTimeNs": nanosegundos,
                    "point": [data_point]
                }
            ).execute()
            if index % 10 == 0:
                print(f"-> Sincronizadas {index} filas... (Último cargado: {peso_valor} kg el {fecha_dt.strftime('%d/%m/%Y')})")
        except Exception as e:
            print(f"Error procesando la fila número {index}: {e}")

    print("\n¡Éxito! Toda la base de datos histórica fue inyectada de forma segura.")

if __name__ == "__main__":
    inyectar_historial_peso()