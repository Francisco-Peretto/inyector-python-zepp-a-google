# Inyector de composición corporal a Google Fit/Health a partir de Zepp Life (Zepp Life Legacy Export)

El script en Python `exportar_a_google.py` permite importar bases de datos históricas de peso y composición corporal provenientes de la exportación de privacidad de **Zepp Life (Legacy)** directamente hacia los servidores centrales de **Google Fit / Google Health** mediante el uso de la API oficial de Google Fitness.

Esta solución parte del inconveniente de que Google sincroniza todos los datos provenientes de la aplicación Zepp Life excepto el peso y la composición corporal debido a discrepancias en los esquemas de bases de datos heredados.

**Nota técnica relevante**: Al día de hoy, las aplicaciones móviles Google Fit y Google Health Connect no pueden mostrar la matriz completa de composición corporal de forma nativa (como masa muscular o grasa visceral), sino únicamente el peso neto. Para suplir esta limitación visual de la interfaz de Android, se anexa en este repositorio el script `graficar_composicion.py`, el cual procesa localmente el conjunto de datos y despliega un tablero interactivo de 4 paneles independientes.

## 🚀 Características
- **Mapeo Dinámico**: Autodetecta el archivo `.csv` de composición corporal en la carpeta local sin necesidad de configurar rutas rígidas en el código. *Nota: El primer archivo CSV encontrado por el búfer será el utilizado, por lo que se recomienda ingresar un solo dataset en el directorio.*
- **Canal Privado Seguro**: Registra y autoriza un *Custom Data Source* automatizado en el perfil de Google del usuario para evitar errores de restricción de escritura en servidores externos (`403 Forbidden`).
- **Autenticación OAuth2**: Implementa el protocolo estándar de tokens temporales de acceso (`token.json`) local para resguardar la ciberseguridad y no exponer credenciales en texto plano.

## 🛠️ Requisitos Previos

### 1. Obtener tus datos de Zepp Life
1. Ingresá a tu aplicación Zepp Life.
2. Dirigite a Perfil → Ajustes → Seguridad y privacidad de la información personal → Ejercer los derechos de usuario.
3. Solicitá la exportación de datos de **Composición Corporal** seleccionando tu rango histórico deseado.
4. Una vez procesado, el archivo `.zip` será enviado a tu correo electrónico. Descomprimilo en tu PC y colocá el archivo `.csv` de métricas (que se encuentra originalmente dentro de la carpeta interna llamada `BODY`) exactamente adentro de la carpeta raíz de este script.

### 2. Configurar la Consola de Google Cloud
Para que el script pueda interactuar de forma segura con la nube de Google, debés generar tus propias llaves de desarrollo (este proceso es personal y obligatorio por regulaciones de protección de datos de Google):
1. Dirigite a la consola de desarrollo: [Google Cloud Console](https://google.com).
2. Creá un nuevo proyecto (ej. `InyectorPeso`) y asegúrate de tenerlo seleccionado en la barra de herramientas superior.
3. En el buscador central de servicios, localizá la **Fitness API** e ingresá para presionar el botón **Habilitar**.
4. En el menú lateral izquierdo, andá a **Pantalla de consentimiento de OAuth**, seleccioná el modo **Externo**, completá los datos básicos de soporte y agregá manualmente en la pestaña de alcances el permiso restringido de escritura corporal: `https://www.googleapis.com/auth/fitness.body.write`.
5. Si mantenés la aplicación en estado de desarrollo, navegá hasta la sección de **Usuarios de prueba** y añadí de forma exacta tu propia dirección de correo de Gmail (la misma que usás en tu teléfono móvil). Si deseás liberar el software para que cualquier usuario lo use de forma universal, hacé clic en el botón **Publicar App**.
6. En el menú lateral andá a **Credenciales**, seleccioná *Crear credenciales -> ID de cliente de OAuth -> Aplicación de escritorio*.
7. Una vez generada la credencial en el servidor, presioná el botón **Descargar JSON**. Renombrá ese archivo descargado exactamente como `client_secret.json` y guardalo en la raíz de la carpeta de este proyecto al lado de los scripts.

## 📦 Instalación y Uso

1. Clonar o descargar este repositorio en tu computadora de escritorio.
2. Abrir una terminal de comandos adentro de la carpeta del proyecto. Se recomienda crear y activar un entorno virtual local (`venv`) para evitar conflictos de dependencias globales en tu sistema operativo:
   ```bash
   python -m venv env
   .\env\Scripts\Activate.ps1
   ```
3. Instalar la matriz de dependencias y librerías oficiales de Google y Pandas:
   ```bash
   pip install -r requirements.txt
   ```
4. Para inyectar tus datos históricos a la nube de Google Fit, ejecutá:
   ```bash
   python exportar_a_google.py
   ```
   *El script abrirá automáticamente una pestaña en tu navegador web predeterminado para realizar el "handshake" seguro de OAuth2. Iniciá sesión con tu cuenta de Gmail de prueba, aceptá la pantalla de advertencia de desarrollo haciendo clic en "Configuración avanzada -> Ir a la aplicación (no segura)" y tildá la casilla azul de permisos corporales. Una vez completado, el script generará localmente el archivo `token.json` y verás correr en la terminal el log de filas sincronizadas.*

5. Para visualizar de forma local e interactiva tus 4 gráficos de control de composición corporal (Grasa, Músculo, Grasa Visceral y Peso) en paralelo y de forma interactiva, ejecutá:
   ```bash
   python graficar_composicion.py
   ```
