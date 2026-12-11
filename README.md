# Generador de Menu del Dia

Aplicacion de escritorio para generar menus diarios de restaurante en formato PDF, HTML y Markdown, con previsualizacion en tiempo real, autocompletado de platos y soporte para multiples idiomas.

## Caracteristicas

- Editor visual de platos (1o, 2o, pescados, postres y salsa del dia).
- Generacion de PDF (con estilo tipo carta clasica) y HTML listo para subir a la web.
- Vista previa automatica y en tiempo real dentro de la propia aplicacion.
- Soporte multi-idioma (Espanol, English, Francais...) con traduccion de los textos del menu.
- Multiples menus simultaneos (Lunes-Viernes Planta Baja, Planta 1, Sabados, Domingos, Festivos, Especiales...).
- Autocompletado de platos con el historial de platos usados.
- Guardado automatico en JSON + generacion de PDF/HTML por menu.
- Impresion directa desde la app con dialogo de Windows (si se tiene pywin32).
- Envio por email (SMTP) y subida por FTP/FTPS/SFTP.
- Interfaz tactil optimizada (botones grandes, teclado numerico, etc.).

## Requisitos

- Python 3.8 o superior
- Windows 10/11 (para impresion directa con pywin32; el resto funciona en cualquier SO)

## Dependencias

Instala las dependencias con:

    pip install -r requirements.txt

O manualmente:

    pip install reportlab pillow pymupdf pywin32 paramiko

### Detalle de cada dependencia

- reportlab: Generacion de los PDFs de los menus. (Obligatoria)
- pillow: Manipulacion de imagenes y vista previa. (Obligatoria)
- pymupdf: Renderizar los PDFs como imagen para la vista previa. (Obligatoria)
- pywin32: Dialogo de impresion nativo de Windows. (Solo Windows, opcional)
- paramiko: Subida por SFTP. (Solo si usas SFTP)

## Como ejecutar

1. Clona el repositorio:

       git clone https://github.com/TU_USUARIO/mi-menu.git
       cd mi-menu

2. Instala las dependencias:

       pip install -r requirements.txt

3. Ejecuta la aplicacion:

       python menu_app.py

## Estructura de archivos

- menu_app.py: Ventana principal y logica.
- opciones.py: Ventana de opciones (precios, fuentes, idiomas...).
- render.py: Generacion de PDF, HTML y Markdown.
- requirements.txt: Dependencias.
- README.md: Este archivo.
- .gitignore: Archivos ignorados por Git.
- menu_data.json: Datos del usuario (no se sube a Git).
- historial_platos.json: Historial de platos para el autocompletado.
- idiomas.json: Traducciones de textos e interfaz.
- (archivos generados): PDFs, HTMLs, MD, backups...

## Configuracion inicial

La primera vez que ejecutes la app, se crearan automaticamente los archivos:

- menu_data.json - con los valores por defecto
- historial_platos.json - con los platos de ejemplo
- idiomas.json - con las traducciones (es, en, fr)

Puedes editar estos archivos manualmente o hacerlo desde la ventana de Opciones de la aplicacion.

### Configurar SMTP (para enviar por email)

En Opciones > Email, rellena:

- smtp_server (ej. smtp.gmail.com)
- smtp_port (ej. 587)
- remitente (tu email)
- password (contrasena de aplicacion de Gmail, no la normal)
- destinatario (a quien se le envia el menu)

### Configurar FTP / FTPS / SFTP

En Opciones > FTP/Web, selecciona el protocolo y rellena:

- ftp_host, ftp_user, ftp_pass, ftp_dir
- Si es SFTP, puedes usar ftp_key (ruta a tu clave SSH privada)

## Contribuir

Las contribuciones son bienvenidas. Si quieres anadir funcionalidades, por favor:

1. Haz un fork del repositorio.
2. Crea una nueva rama con tu feature: git checkout -b feature/nueva-funcionalidad.
3. Haz commit de los cambios: git commit -m "Anade nueva funcionalidad".
4. Haz push a tu rama: git push origin feature/nueva-funcionalidad.
5. Abre un Pull Request.

## Licencia

Este proyecto esta bajo la licencia MIT.