# menu_app.py
import json
import os
import smtplib
import datetime
import io
from email.message import EmailMessage
from tkinter import (
    Tk, Label, Entry, Button, Text, StringVar, BooleanVar,
    Frame, Scrollbar, Canvas, messagebox, filedialog, ttk,
    Toplevel, Checkbutton, Listbox
)
from render import generar_pdf, generar_html, generar_md
from opciones import VentanaOpciones

JSON_FILE = "menu_data.json"
IDIOMAS_FILE = "idiomas.json"
HISTORIAL_FILE = "historial_platos.json"
PDF_LV = "menu_lv.pdf"; PDF_SAB = "menu_sabado.pdf"
HTML_LV = "menu_lv.html"; HTML_SAB = "menu_sabado.html"
MD_LV = "menu_lv.md"; MD_SAB = "menu_sabado.md"

A4_W = int(210 / 25.4 * 96)
A4_H = int(297 / 25.4 * 96)


def generar_idiomas_por_defecto():
    """Si el archivo idiomas.json no existe, lo crea con los idiomas por defecto."""
    if os.path.exists(IDIOMAS_FILE):
        return  # Ya existe, no hacemos nada
    
    idiomas_defecto = {
        "es": {
            "nombre": "Español",
            "traducciones": {
                "plato1": "1 PLATO",
                "plato2": "2 PLATO",
                "pescados": "PESCADOS",
                "postres": "POSTRES",
                "bebidas_incluidas": "VINO 1/2b y CASERA O AGUA O UNA CAÑA, INCLUIDO EN EL MENU.",
                "bebidas_suplemento": "Refresco, Jarra de cerveza, Vino de Rioja o Sidra suplemento 1,5 (bot agua plástico 2€)",
                "no_cafe": "(No se cambia café por postre)",
                "vino_anio": "Vino de Año o Sidra 1.50 euros de suplemento por persona"
            },
            "interfaz": {
                "precios": "Precios",
                "textos": "Textos",
                "fuentes": "Fuentes",
                "logo": "Logo",
                "email": "Email",
                "ftp": "FTP/Web",
                "menus": "Menús",
                "guardar": "Guardar",
                "cancelar": "Cancelar",
                "imprimir": "Imprimir",
                "crear_pdf": "Crear PDF",
                "crear_html": "Crear HTML",
                "mandar_email": "Mandar Email",
                "subir_web": "Subir Web",
                "guardar_todo": "Guardar Todo",
                "opciones": "Opciones",
                "editor_platos": "EDITOR DE PLATOS"
            }
        },
        "en": {
            "nombre": "English",
            "traducciones": {
                "plato1": "1st COURSE",
                "plato2": "2nd COURSE",
                "pescados": "FISH",
                "postres": "DESSERTS",
                "bebidas_incluidas": "WINE 1/2b AND HOUSE WINE OR WATER OR A BEER, INCLUDED IN THE MENU.",
                "bebidas_suplemento": "Soft drink, Jug of beer, Rioja Wine or Cider supplement 1.5 (plastic water bottle 2€)",
                "no_cafe": "(Coffee cannot be exchanged for dessert)",
                "vino_anio": "House Wine or Cider 1.50 euros supplement per person"
            },
            "interfaz": {
                "precios": "Prices",
                "textos": "Texts",
                "fuentes": "Fonts",
                "logo": "Logo",
                "email": "Email",
                "ftp": "FTP/Web",
                "menus": "Menus",
                "guardar": "Save",
                "cancelar": "Cancel",
                "imprimir": "Print",
                "crear_pdf": "Create PDF",
                "crear_html": "Create HTML",
                "mandar_email": "Send Email",
                "subir_web": "Upload Web",
                "guardar_todo": "Save All",
                "opciones": "Options",
                "editor_platos": "DISH EDITOR"
            }
        },
        "fr": {
            "nombre": "Français",
            "traducciones": {
                "plato1": "1er PLAT",
                "plato2": "2ème PLAT",
                "pescados": "POISSONS",
                "postres": "DESSERTS",
                "bebidas_incluidas": "VIN 1/2b ET VIN MAISON OU EAU OU UNE BIÈRE, INCLUS DANS LE MENU.",
                "bebidas_suplemento": "Soda, Pichet de bière, Vin de Rioja ou Cidre supplément 1,5 (bouteille d'eau en plastique 2€)",
                "no_cafe": "(Le café ne peut pas être échangé contre un dessert)",
                "vino_anio": "Vin de l'Année ou Cidre supplément 1,50 euros par personne"
            },
            "interfaz": {
                "precios": "Prix",
                "textos": "Textes",
                "fuentes": "Polices",
                "logo": "Logo",
                "email": "Email",
                "ftp": "FTP/Web",
                "menus": "Menus",
                "guardar": "Enregistrer",
                "cancelar": "Annuler",
                "imprimir": "Imprimer",
                "crear_pdf": "Créer PDF",
                "crear_html": "Créer HTML",
                "mandar_email": "Envoyer Email",
                "subir_web": "Télécharger Web",
                "guardar_todo": "Enregistrer Tout",
                "opciones": "Options",
                "editor_platos": "ÉDITEUR DE PLATS"
            }
        }
    }
    
    try:
        with open(IDIOMAS_FILE, "w", encoding="utf-8") as f:
            json.dump(idiomas_defecto, f, ensure_ascii=False, indent=2)
        print(f"Archivo {IDIOMAS_FILE} creado con los idiomas por defecto.")
    except Exception as e:
        print(f"No se pudo crear {IDIOMAS_FILE}: {e}")

def cargar_idiomas():
    if os.path.exists(IDIOMAS_FILE):
        try:
            with open(IDIOMAS_FILE, "r", encoding="utf-8-sig") as f:
                return json.load(f)
        except Exception:
            pass
    return {"es": {"nombre": "Español"}}


def bloque_platos_defecto():
    return {
        "plato1": ["ALUBIAS ROJAS CON SACRAMENTOS", "VAINAS CON REFRITO DE PIMENTON", "TALLARINES BOLOÑESA Y PARMESANO", "ENSALADA TRES QUESOS CON NUECES", "ENSALADA MIXTA"],
        "plato2": ["SECRETO PLANCHA CON PIMIENTOS", "FILETE DE TERNERA A LA PLANCHA", "TXURRASCO DE TERNERA A LA PLANCHA", "HIGADO PLANCHA CON CEBOLLA POCHADA", "TXULETA DE CERDO CON AJITOS", "JAMON YORK PLANCHA", "LOMO ADOBADO A LA PLANCHA", "PECHUGA EMPANADA", "SAN JACOBO DE LOMO", "SAN JACOBO DE POLLO"],
        "pescados": ["CORVINA PLANCHA CON AJITOS", "FILETES DE GALLO SAN PEDRO AL HORNO"],
        "postres": ["BRAZO RELLENO DE NATA", "TARTA DE TRES CHOCOLATES", "MACEDONIA DE FRUTAS", "FLAN DE HUEVO", "CUAJADA", "HELADO", "YOGURT", "FRUTA DEL TIEMPO"],
        "salsa_nombre": "",
    }


ESTILO_DEF = {
    "fuente_menu":              {"font": "Helvetica", "size": 20, "bold": True,  "italic": True,  "align": "center", "color": "#000000", "underline": False},
    "fuente_medio_menu":        {"font": "Helvetica", "size": 13, "bold": True,  "italic": False, "align": "center", "color": "#000000", "underline": False},
    "fuente_titulo_platos":     {"font": "Helvetica", "size": 14, "bold": True,  "italic": True,  "align": "center", "color": "#1F2A8C", "underline": True},
    "fuente_platos":            {"font": "Helvetica", "size": 13, "bold": False, "italic": False, "align": "center", "color": "#000000", "underline": False},
    "fuente_salsa":             {"font": "Helvetica", "size": 13, "bold": True,  "italic": True,  "align": "center", "color": "#000000", "underline": False},
    "fuente_bebidas_incluidas": {"font": "Helvetica", "size": 11, "bold": True,  "italic": True,  "align": "center", "color": "#000000", "underline": False},
    "fuente_bebidas_extras":    {"font": "Helvetica", "size": 11, "bold": False, "italic": False, "align": "center", "color": "#000000", "underline": False},
    "fuente_notas1":           {"font": "Helvetica", "size": 11, "bold": False, "italic": True,  "align": "center", "color": "#000000", "underline": False},
    "fuente_fecha":             {"font": "Helvetica", "size": 11, "bold": False, "italic": False, "align": "right",  "color": "#000000", "underline": False},
    "fuente_notas2":         {"font": "Helvetica", "size": 11, "bold": False, "italic": False, "align": "left",   "color": "#000000", "underline": False},
}


DEFAULT_DATA = {
    "precios": {"menu": "14", "medio_menu": "11", "refrescos": "1,5", "vino_sidra": "1,5", "botella_agua": "2"},
    "textos_fijos": {
        "plato1": "1 PLATO", "plato2": "2 PLATO", "pescados": "PESCADOS", "postres": "POSTRES",
        "bebidas_incluidas": "VINO 1/2b y CASERA O AGUA O UNA CAÑA, INCLUIDO EN EL MENU.",
        "bebidas_suplemento": "Refresco, Jarra de cerveza, Vino de Rioja o Sidra suplemento 1,5 (bot agua plástico 2€)",
        "no_cafe": "(No se cambia café por postre)",
        "vino_anio": "Vino de Año o Sidra 1.50 euros de suplemento por persona",
    },
    "platos": {
        "lv_pb": {**bloque_platos_defecto(), "nombre": "Lunes-Viernes Planta Baja"},
        "lv_p1": {**bloque_platos_defecto(), "nombre": "Lunes-Viernes Planta 1"},
        "sabado": {**bloque_platos_defecto(), "nombre": "Sábados"},
        "domingo": {**bloque_platos_defecto(), "nombre": "Domingos"},
        "festivo": {**bloque_platos_defecto(), "nombre": "Festivos"},
        "especial": {**bloque_platos_defecto(), "nombre": "Especiales"}
    },
    "menu_actual": "lv_pb",
    "imagen": "logo.png",
    "fecha": datetime.date.today().strftime("%d/%m/%Y"),
    "idioma_actual": "es",
    "opciones": {k: dict(v) for k, v in ESTILO_DEF.items()},
    "email": {"smtp_server": "smtp.gmail.com", "smtp_port": 587, "remitente": "", "password": "", "destinatario": ""},
    "web": {"protocolo": "FTP", "ftp_host": "", "ftp_port": "", "ftp_user": "", "ftp_pass": "", "ftp_dir": "/", "ftp_key": ""},
}


def merge_dicts(base, upd):
    for k, v in base.items():
        if isinstance(v, dict):
            upd.setdefault(k, {})
            merge_dicts(v, upd[k])
        else:
            upd.setdefault(k, v)
    return upd


def cargar_datos():
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        data.setdefault("opciones", {})
        for k, v in ESTILO_DEF.items():
            data["opciones"].setdefault(k, dict(v))
            if not isinstance(data["opciones"][k], dict):
                data["opciones"][k] = dict(v)
            else:
                for kk, vv in v.items():
                    data["opciones"][k].setdefault(kk, vv)
        data.setdefault("textos_fijos", {})
        data["textos_fijos"].pop("salsa", None)
        
        # Asegurar que cada menú tiene nombre y salsa
        for t in data.get("platos", {}).keys():
            data["platos"][t].setdefault("salsa_nombre", "")
            data["platos"][t].setdefault("nombre", t.capitalize())
            
        for _k in data["opciones"]:
            data["opciones"][_k].setdefault("underline", False)
            data["opciones"][_k].setdefault("color", "#000000")
        return merge_dicts(DEFAULT_DATA, data)
    return json.loads(json.dumps(DEFAULT_DATA))


def guardar_datos(data):
    with open(JSON_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def cargar_historial():
    if os.path.exists(HISTORIAL_FILE):
        try:
            with open(HISTORIAL_FILE, "r", encoding="utf-8-sig") as f:
                return json.load(f)
        except Exception:
            pass
    return {"plato1": [], "plato2": [], "pescados": [], "postres": []}


def guardar_historial(hist):
    try:
        with open(HISTORIAL_FILE, "w", encoding="utf-8", newline="\n") as f:
            json.dump(hist, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def actualizar_historial(hist, blq):
    for sec in ("plato1", "plato2", "pescados", "postres"):
        existentes = {p.upper() for p in hist.get(sec, [])}
        for plato in blq.get(sec, []):
            pl = plato.strip().upper()
            if pl and pl not in existentes:
                hist.setdefault(sec, []).append(pl)
                existentes.add(pl)
    return hist


def enviar_email(data, pdf_path):
    cfg = data["email"]
    if not (cfg["remitente"] and cfg["password"] and cfg["destinatario"]):
        messagebox.showwarning("Email", "Configura SMTP en Opciones.")
        return
    msg = EmailMessage()
    msg["Subject"] = f"Menú del día {data['fecha']}"
    msg["From"] = cfg["remitente"]
    msg["To"] = cfg["destinatario"]
    msg.set_content("Adjunto el menú del día.")
    with open(pdf_path, "rb") as f:
        msg.add_attachment(f.read(), maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))
    try:
        with smtplib.SMTP(cfg["smtp_server"], int(cfg["smtp_port"])) as s:
            s.starttls()
            s.login(cfg["remitente"], cfg["password"])
            s.send_message(msg)
        messagebox.showinfo("Email", "Correo enviado.")
    except Exception as e:
        messagebox.showerror("Email", str(e))


class MenuApp:
    def __init__(self, root):
        self.root = root
        root.title("Generador Menú del Día")
        root.geometry("1500x920")
        self.data = cargar_datos()
        self.idiomas = cargar_idiomas()
        self.historial = cargar_historial()
        self.tipo_actual = self.data.get("menu_actual", "lv_pb")
        self.preview_job = None
        self.build_ui()
        self.cargar_en_ui()
        self.programar_preview()
        
        # Comprobar fuentes faltantes al arrancar (solo una vez)
        try:
            from render import obtener_fuentes_faltantes
            faltantes = obtener_fuentes_faltantes()
            # Si el JSON ya está marcado como "revisado", no volver a avisar
            if faltantes and not self.data.get("_fuentes_revisadas"):
                bases = sorted(set(f.split("-")[0] for f in faltantes))
                self.root.after(500, lambda: self._avisar_fuentes_faltantes(bases))
        except Exception:
            pass

    def _avisar_fuentes_faltantes(self, bases):
        """Muestra un aviso y sustituye las fuentes faltantes por Helvetica."""
        resp = messagebox.askyesno(
            "Fuentes no disponibles",
            "Las siguientes fuentes no están instaladas en el sistema:\n\n"
            "  - " + "\n  - ".join(bases) + "\n\n"
            "¿Quieres sustituirlas automáticamente por Helvetica para que el PDF se vea bien?\n\n"
            "Si dices No, se usarán también Helvetica como fallback, pero el aviso volverá a aparecer la próxima vez."
        )
        
        if resp:
            # Sustituir las fuentes faltantes por Helvetica en las opciones
            for clave, cfg in self.data["opciones"].items():
                fuente_actual = cfg.get("font", "Helvetica")
                base_actual = fuente_actual.split("-")[0]
                if base_actual in bases:
                    cfg["font"] = "Helvetica"
                    # Si era Bold o Italic, mantener los estilos como combinación
                    if "Bold" in fuente_actual:
                        cfg["bold"] = True
                    if "Italic" in fuente_actual:
                        cfg["italic"] = True
                    print(f"Sustituida '{fuente_actual}' por 'Helvetica' en {clave}")
            
            # Marcar como revisado para no volver a avisar
            self.data["_fuentes_revisadas"] = True
            
            # Guardar cambios
            try:
                guardar_datos(self.data)
                messagebox.showinfo("Fuentes", "Fuentes sustituidas y guardadas correctamente.")
            except Exception as e:
                messagebox.showerror("Fuentes", f"No se pudieron guardar los cambios:\n{e}")
            
            # Refrescar la vista previa
            self.programar_preview()
        else:
            # El usuario dice que no: marcamos como revisado también para no volver a molestar
            self.data["_fuentes_revisadas"] = True
            try:
                guardar_datos(self.data)
            except Exception:
                pass
    def t(self, key, default):
        idioma = self.data.get("idioma_actual", "es")
        info = getattr(self, "idiomas", {}).get(idioma, {})
        return info.get("interfaz", {}).get(key, default)

    def build_ui(self):
        top = Frame(self.root, pady=6, padx=8)
        top.pack(fill="x")
        Label(top, text="Menú:", font=("Helvetica", 11, "bold")).pack(side="left")
        
        self.menu_var = StringVar()
        self.combo_menus = ttk.Combobox(top, textvariable=self.menu_var, state="readonly", width=30)
        self.combo_menus.pack(side="left", padx=6)
        
        def cambiar_menu(event=None):
            nombre = self.combo_menus.get()
            for k, v in self.data["platos"].items():
                if v.get("nombre") == nombre:
                    self.tipo_actual = k
                    self.data["menu_actual"] = k
                    guardar_datos(self.data)
                    self.cargar_en_ui()
                    self.programar_preview()
                    break
        self.combo_menus.bind("<<ComboboxSelected>>", cambiar_menu)
        
        Button(top, text="📥 Importar", command=self.importar_menu).pack(side="right", padx=3)
        Button(top, text="📤 Exportar", command=self.exportar_menu).pack(side="right", padx=3)
        
        frame_idioma = Frame(top)
        frame_idioma.pack(side="right", padx=10)
        Label(frame_idioma, text="Idioma:", font=("Helvetica", 10)).pack(side="left", padx=(0, 5))
        self.lista_idiomas = [v.get("nombre", k) for k, v in self.idiomas.items()]
        claves_idiomas = list(self.idiomas.keys())
        idioma_actual = self.data.get("idioma_actual", "es")
        if idioma_actual not in claves_idiomas:
            idioma_actual = "es"
            self.data["idioma_actual"] = idioma_actual
        idx_actual = claves_idiomas.index(idioma_actual)
        self.combo_idioma = ttk.Combobox(frame_idioma, values=self.lista_idiomas, state="readonly", width=15)
        self.combo_idioma.current(idx_actual)
        self.combo_idioma.pack(side="left")
        
        def cambiar_idioma(event=None):
            idx = self.combo_idioma.current()
            if idx >= 0:
                nuevo_idioma = claves_idiomas[idx]
                self.data["idioma_actual"] = nuevo_idioma
                try: guardar_datos(self.data)
                except Exception: pass
                for w in self.root.winfo_children():
                    w.destroy()
                self.build_ui()
                self.cargar_en_ui()
                self.programar_preview()
        self.combo_idioma.bind("<<ComboboxSelected>>", cambiar_idioma)

        main = Frame(self.root)
        main.pack(fill="both", expand=True)

        # --- Izquierda: Botones (sin scroll) ---
        left = Frame(main, padx=6, pady=6, width=100)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        
        btns_frame = Frame(left)
        btns_frame.pack(fill="both", expand=True)
        
        # Aumentamos la altura un 10% (de 60 a 66 px)
        BTN_W = 82
        BTN_H = 59
        
        botones = [
            ("🖨", self.t("imprimir", "Imprimir"), "",         self.imprimir_pdf),
            ("📄", self.t("crear_pdf", "Crear PDF"), "",       self.generar_pdf_btn),
            ("🌐", self.t("crear_html", "Crear HTML"), "",     self.generar_html_btn),
            ("📧", self.t("mandar_email", "Mandar Email"), "", self.mandar_email),
            ("☁",  self.t("subir_web", "Subir Web"), "",      self.subir_web),
            ("💾", self.t("guardar", "Guardar"), "",           self.guardar_todo),
            ("📚", self.t("guardar_todo", "Guardar Todo"), "", lambda: self.guardar_todo(todos=True)),
            ("⚙",  self.t("opciones", "Opciones"), "",         self.abrir_opciones),
        ]
        for icono, l1, l2, cmd in botones:
            cont = Frame(btns_frame, width=BTN_W, height=BTN_H, bd=1, relief="ridge", bg="#f0f0f0")
            cont.pack(pady=6)
            cont.pack_propagate(False)
            
            lbl_icono = Label(cont, text=icono, font=("Segoe UI Emoji", 14), bd=0, bg="#f0f0f0")
            lbl_icono.pack(pady=(2, 0))
            
            lbl_l1 = Label(cont, text=l1, font=("Helvetica", 8, "bold"), wraplength=BTN_W-4, bg="#f0f0f0")
            lbl_l1.pack(pady=(0, 0))
            
            lbl_l2 = None
            if l2:
                lbl_l2 = Label(cont, text=l2, font=("Helvetica", 8), bg="#f0f0f0")
                lbl_l2.pack(pady=(0, 0))
                
            # Función para iluminar el botón
            def iluminar(event, frame=cont, c_icono=lbl_icono, c_l1=lbl_l1, c_l2=lbl_l2):
                color = "#d4e6f1" # Azul muy claro
                frame.configure(bg=color)
                c_icono.configure(bg=color)
                c_l1.configure(bg=color)
                if c_l2: c_l2.configure(bg=color)

            # Función para apagar el botón
            def apagar(event, frame=cont, c_icono=lbl_icono, c_l1=lbl_l1, c_l2=lbl_l2):
                color = "#f0f0f0" # Color original
                frame.configure(bg=color)
                c_icono.configure(bg=color)
                c_l1.configure(bg=color)
                if c_l2: c_l2.configure(bg=color)

            # Enlazar eventos para el efecto visual
            for w in cont.winfo_children():
                w.bind("<ButtonPress-1>", iluminar)
                w.bind("<ButtonRelease-1>", apagar)
                w.bind("<Button-1>", lambda e, c=cmd: c()) # Mantiene el clic original
                
            cont.bind("<ButtonPress-1>", iluminar)
            cont.bind("<ButtonRelease-1>", apagar)
            cont.bind("<Button-1>", lambda e, c=cmd: c())
        centro = Frame(main, padx=6, pady=6)
        centro.pack(side="left", fill="both", expand=False)
        Label(centro, text=self.t("editor_platos", "EDITOR DE PLATOS"), font=("Helvetica", 10, "bold")).pack(anchor="w")
        cv = Canvas(centro, width=330)
        sc = Scrollbar(centro, orient="vertical", command=cv.yview)
        self.inner = Frame(cv)
        self.inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.create_window((0, 0), window=self.inner, anchor="nw")
        cv.configure(yscrollcommand=sc.set)
        cv.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        
        self.textos = {}
        alturas = {"plato1": 11, "plato2": 13, "pescados": 7, "postres": 12}
        for sec in ["plato1", "plato2", "pescados", "postres"]:
            f = Frame(self.inner, pady=3)
            f.pack(fill="x")
            Label(f, text=sec.upper(), font=("Helvetica", 9, "bold")).pack(anchor="w")
            row_frame = Frame(f)
            row_frame.pack(fill="x")
            t = Text(row_frame, height=alturas[sec], width=34, wrap="word")
            t.pack(side="left", fill="x", expand=True)
            t.bind("<KeyRelease>", lambda e, s=sec: self._on_key_release(e, s))
            def borrar_linea(widget=t):
                try:
                    idx = widget.index("insert")
                    widget.delete(f"{idx} linestart", f"{idx} lineend + 1 chars")
                except Exception:
                    pass
            b_borrar = Button(row_frame, text="✖", width=2, height=1, bg="#F44336", fg="white", font=("Helvetica", 9, "bold"), command=borrar_linea)
            b_borrar.pack(side="right", padx=(2, 0), anchor="n")
            self.textos[sec] = t
            
        fsalsa = Frame(self.inner, pady=6)
        fsalsa.pack(fill="x")
        Label(fsalsa, text="SALSA PARA LAS CARNES …...", font=("Helvetica", 9, "bold")).pack(anchor="w")
        self.salsa_var = StringVar()
        Entry(fsalsa, textvariable=self.salsa_var, width=38).pack(fill="x")
        self.salsa_var.trace_add("write", lambda *a: self.programar_preview())

        right = Frame(main, padx=6, pady=6)
        right.pack(side="right", fill="both", expand=True)
        Label(right, text="VISTA PREVIA (auto)", font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.preview_holder = Frame(right)
        self.preview_holder.pack(fill="both", expand=True)
        self.preview_canvas = Canvas(self.preview_holder, bg="#d9d9d9")
        vscroll = Scrollbar(self.preview_holder, orient="vertical", command=self.preview_canvas.yview)
        hscroll = Scrollbar(self.preview_holder, orient="horizontal", command=self.preview_canvas.xview)
        self.preview_canvas.configure(yscrollcommand=vscroll.set, xscrollcommand=hscroll.set)
        self.preview_canvas.grid(row=0, column=0, sticky="nsew")
        vscroll.grid(row=0, column=1, sticky="ns")
        hscroll.grid(row=1, column=0, sticky="ew")
        self.preview_holder.rowconfigure(0, weight=1)
        self.preview_holder.columnconfigure(0, weight=1)
        self.preview_canvas.bind("<Configure>", lambda e: self.programar_preview())
        self.preview_img = None

        # Rellenar el selector de menús
        nombres_menus = [v.get("nombre", k) for k, v in self.data["platos"].items()]
        self.combo_menus["values"] = nombres_menus
        menu_actual = self.data["platos"].get(self.tipo_actual, {})
        nombre_actual = menu_actual.get("nombre", list(self.data["platos"].keys())[0])
        self.combo_menus.set(nombre_actual)

    def obtener_textos_idioma(self):
        idioma = self.data.get("idioma_actual", "es")
        info = self.idiomas.get(idioma, {})
        return info.get("traducciones", {})

    def programar_preview(self):
        if self.preview_job:
            try: self.root.after_cancel(self.preview_job)
            except Exception: pass
        self.preview_job = self.root.after(600, self.actualizar_preview)

    def _avisar_solapamiento(self):
        try:
            alineacion_notas2 = self.data["opciones"]["fuente_notas2"]["align"]
            alineacion_fecha = self.data["opciones"]["fuente_fecha"]["align"]
            if alineacion_notas2 == "right" and alineacion_fecha == "right":
                messagebox.showwarning(
                    "Aviso de solapamiento",
                    "El texto de notas2 y la fecha están ambos alineados a la derecha.\n"
                    "Se mostrará solo la fecha para evitar que se superpongan."
                )
        except Exception:
            pass
    def actualizar_preview(self):
        try:
            data = self.recoger_datos(guardar=False)
            path = f"preview_{self.tipo_actual}.pdf"
            generar_pdf(data, self.tipo_actual, path, textos=self.obtener_textos_idioma())
            import pymupdf as fitz
            doc = fitz.open(path)
            pix = doc[0].get_pixmap(dpi=110)
            from PIL import Image, ImageTk
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            canvas_w = max(self.preview_canvas.winfo_width(), 600)
            margen = 20
            disp_w = canvas_w - 2 * margen
            escala = disp_w / A4_W
            disp_h = int(A4_H * escala)
            img_show = img.resize((disp_w, disp_h), Image.LANCZOS)
            self.preview_img = ImageTk.PhotoImage(img_show)
            self.preview_canvas.delete("all")
            self.preview_canvas.create_rectangle(margen - 1, margen - 1, margen + disp_w + 1, margen + disp_h + 1, outline="#333", width=2, fill="white")
            self.preview_canvas.create_image(margen, margen, anchor="nw", image=self.preview_img)
            self.preview_canvas.configure(scrollregion=(0, 0, disp_w + 2 * margen, disp_h + 2 * margen))
            self.preview_canvas.xview_moveto(0)
            self.preview_canvas.yview_moveto(0)
            doc.close()
        except Exception as e:
            print("Preview error:", e)

    def _on_key_release(self, event, seccion):
        self.programar_preview()
        teclas_ignoradas = ("BackSpace", "Delete", "Left", "Right", "Up", "Down", 
                            "Home", "End", "Prior", "Next", "Shift_L", "Shift_R",
                            "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock",
                            "Escape", "Return", "Tab")
        if event.keysym in teclas_ignoradas:
            if event.keysym == "Escape":
                self._ocultar_autocompletado()
            return
        if hasattr(self, "_autocompletado_job") and self._autocompletado_job:
            try: self.root.after_cancel(self._autocompletado_job)
            except Exception: pass
        self._autocompletado_job = self.root.after(200, lambda: self._buscar_autocompletado(event, seccion))

    def _buscar_autocompletado(self, event, seccion):
        widget = event.widget
        try:
            pos = widget.index("insert")
            texto_antes = widget.get(f"{pos} linestart", pos)
            palabras = texto_antes.split()
            palabra = palabras[-1] if palabras else ""
        except Exception: palabra = ""
        if len(palabra) < 2:
            self._ocultar_autocompletado()
            return
        try:
            historial = cargar_historial()
            platos = historial.get(seccion, [])
        except Exception: platos = []
        coincidencias = [p for p in platos if palabra.upper() in p.upper()]
        if not coincidencias:
            self._ocultar_autocompletado()
            return
        self._mostrar_autocompletado(widget, coincidencias, palabra)

    def _mostrar_autocompletado(self, widget, coincidencias, palabra_actual):
        if hasattr(self, "_autocompletado_win") and self._autocompletado_win:
            try: self._autocompletado_win.destroy()
            except Exception: pass
        win = Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        lb = Listbox(win, font=("Helvetica", 11), height=min(6, len(coincidencias)))
        lb.pack(side="left", fill="both", expand=True)
        scroll = Scrollbar(win, orient="vertical", command=lb.yview)
        scroll.pack(side="right", fill="y")
        lb.config(yscrollcommand=scroll.set)
        for p in coincidencias: lb.insert("end", p)
        self._autocompletado_win = win
        self._autocompletado_lb = lb
        self._autocompletado_widget = widget
        self._autocompletado_palabra = palabra_actual
        lb.selection_set(0)
        lb.activate(0)
        try:
            x = widget.winfo_rootx()
            y = widget.winfo_rooty() + widget.winfo_height() + 2
            ancho = widget.winfo_width()
            alto = min(150, len(coincidencias) * 20)
            win.geometry(f"{ancho}x{alto}+{x}+{y}")
        except Exception: win.geometry("300x150+100+100")
        win.update()
        def insertar(event=None):
            sel = lb.curselection()
            if sel:
                texto = lb.get(sel[0])
                widget.delete(f"insert -{len(self._autocompletado_palabra)} chars", "insert")
                widget.insert("insert", texto)
                self.programar_preview()
            self._ocultar_autocompletado()
            widget.focus_set()
        lb.bind("<Double-Button-1>", insertar)
        lb.bind("<ButtonRelease-1>", insertar)
        win.bind("<FocusOut>", lambda e: self._ocultar_autocompletado())
        def mover_abajo(event):
            if lb.curselection():
                idx = lb.curselection()[0]
                if idx < lb.size() - 1:
                    lb.selection_clear(0, "end")
                    lb.selection_set(idx + 1)
                    lb.activate(idx + 1)
                    lb.see(idx + 1)
            return "break"
        def mover_arriba(event):
            if lb.curselection():
                idx = lb.curselection()[0]
                if idx > 0:
                    lb.selection_clear(0, "end")
                    lb.selection_set(idx - 1)
                    lb.activate(idx - 1)
                    lb.see(idx - 1)
            return "break"
        def aceptar_enter(event):
            insertar()
            return "break"
        widget.unbind("<Down>")
        widget.unbind("<Up>")
        widget.unbind("<Return>")
        widget.bind("<Down>", mover_abajo)
        widget.bind("<Up>", mover_arriba)
        widget.bind("<Return>", aceptar_enter)
        def limpiar_bindings(event=None):
            widget.unbind("<Down>")
            widget.unbind("<Up>")
            widget.unbind("<Return>")
            if hasattr(self, "_autocompletado_win") and self._autocompletado_win:
                try: self._autocompletado_win.destroy()
                except Exception: pass
                self._autocompletado_win = None
        win.bind("<Destroy>", limpiar_bindings)

    def _ocultar_autocompletado(self):
        if hasattr(self, "_autocompletado_win") and self._autocompletado_win:
            try: self._autocompletado_win.destroy()
            except Exception: pass
            self._autocompletado_win = None

    def cambiar_tipo(self):
        self.recoger_datos(guardar=True)
        self.tipo_actual = self.menu_var.get()
        self.cargar_en_ui()

    def cargar_en_ui(self):
        blq = self.data["platos"].get(self.tipo_actual, {})
        for sec, t in self.textos.items():
            t.delete("1.0", "end")
            t.insert("1.0", "\n".join(blq.get(sec, [])))
        self.salsa_var.set(blq.get("salsa_nombre", ""))
        self.programar_preview()

    def recoger_datos(self, guardar=False):
        self.data["fecha"] = datetime.date.today().strftime("%d/%m/%Y")
        blq = self.data["platos"].get(self.tipo_actual, {})
        for sec, t in self.textos.items():
            lineas = [l.strip() for l in t.get("1.0", "end").splitlines() if l.strip()]
            blq[sec] = lineas
        blq["salsa_nombre"] = self.salsa_var.get().strip()
        if guardar:
            guardar_datos(self.data)
        return self.data

    def guardar_datos(self):
        guardar_datos(self.data)
        try:
            self.historial = actualizar_historial(self.historial, self.data["platos"].get(self.tipo_actual, {}))
            guardar_historial(self.historial)
        except Exception: pass

    def imprimir_pdf(self):
        try:
            data = self.recoger_datos()
            path = f"menu_{self._nombre_archivo(self.tipo_actual)}.pdf"
            
            if os.name != "nt":
                messagebox.showerror("Imprimir", "Solo Windows.")
                return
                
            try:
                import win32print
                import win32api
            except ImportError:
                messagebox.showerror("Imprimir", "Falta pywin32. Instálalo con:\npip install pywin32")
                return
                
            try:
                impresoras = [p[2] for p in win32print.EnumPrinters(
                    win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)]
                if not impresoras:
                    messagebox.showerror("Imprimir", "No hay impresoras instaladas.")
                    return
                default_printer = win32print.GetDefaultPrinter()
            except Exception as e:
                messagebox.showerror("Imprimir", f"Error obteniendo impresoras:\n{e}")
                return

            # Diálogo de impresión
            dlg = Toplevel(self.root)
            dlg.title("Opciones de impresión")
            dlg.transient(self.root)
            dlg.resizable(False, False)
            dlg.grab_set()
            
            Label(dlg, text="Impresora:", font=("Helvetica", 11, "bold")).pack(anchor="center", pady=(15, 2))
            combo_imp = ttk.Combobox(dlg, values=impresoras, width=38, state="readonly", font=("Helvetica", 11))
            combo_imp.set(default_printer)
            combo_imp.pack(pady=(0, 10))
            
            frame_opciones = Frame(dlg)
            frame_opciones.pack(pady=(0, 10), padx=15)
            
            Label(frame_opciones, text="Orientación:", font=("Helvetica", 11, "bold")).pack(anchor="center")
            var_orient = StringVar(value="Vertical")
            f_radios = Frame(frame_opciones)
            f_radios.pack(anchor="center", pady=(2, 6))
            ttk.Radiobutton(f_radios, text="Vertical", variable=var_orient, value="Vertical").pack(side="left", padx=(0, 15))
            ttk.Radiobutton(f_radios, text="Horizontal", variable=var_orient, value="Horizontal").pack(side="left")
            
            Label(frame_opciones, text="Tamaño de hoja:", font=("Helvetica", 11, "bold")).pack(anchor="center")
            var_tamano = StringVar(value="A4")
            combo_tam = ttk.Combobox(frame_opciones, textvariable=var_tamano, values=["A4", "A5", "Carta (Letter)", "Oficio (Legal)"], state="readonly", width=15, font=("Helvetica", 11))
            combo_tam.pack(anchor="center", pady=(2, 0))
            
            frame_copias = Frame(dlg)
            frame_copias.pack(fill="x", pady=(5, 5))
            Label(frame_copias, text="Número de copias:", font=("Helvetica", 12, "bold")).pack(anchor="center")
            var_copias = StringVar(value="1")
            entry_copias = Entry(frame_copias, textvariable=var_copias, width=10, font=("Helvetica", 24, "bold"), justify="center")
            entry_copias.pack(pady=(2, 5))
            
            teclado_frame = Frame(frame_copias)
            teclado_frame.pack(padx=15)
            
            def escribir(txt):
                actual = var_copias.get()
                if txt == "←": var_copias.set(actual[:-1] if actual else "")
                elif txt == "C": var_copias.set("")
                else:
                    if actual == "0": actual = ""
                    var_copias.set(actual + txt)
                    
            def aceptar():
                printer = combo_imp.get()
                try: copies = int(var_copias.get().replace(",", ""))
                except ValueError: copies = 1
                if copies < 1: copies = 1
                orient = var_orient.get()
                tam = var_tamano.get()
                ajustar = var_ajustar.get()
                dlg.destroy()
                
                from reportlab.lib.pagesizes import A4, A5, LETTER, LEGAL
                tamaño_map = {"A4": A4, "A5": A5, "Carta (Letter)": LETTER, "Oficio (Legal)": LEGAL}
                p_size = tamaño_map.get(tam, A4)
                landscape = (orient == "Horizontal")
                temp_pdf = path.replace(".pdf", "_temp_print.pdf")
                
                generar_pdf(data, self.tipo_actual, temp_pdf, pagesize=p_size, landscape=landscape, 
                           ajustar_hoja=ajustar, textos=self.obtener_textos_idioma())
                self._enviar_a_imprimir(temp_pdf, printer, copies)
                
            def cancelar():
                dlg.destroy()
                
            teclas = [["7", "8", "9"], ["4", "5", "6"], ["1", "2", "3"], [",", "0", "←"]]
            for r_idx, fila in enumerate(teclas):
                for c_idx, txt in enumerate(fila):
                    if r_idx == 1 and c_idx == 0:
                        b_cancel = Button(teclado_frame, text="Cancelar", width=8, height=4, font=("Helvetica", 10, "bold"), bg="#F44336", fg="white", command=cancelar)
                        b_cancel.grid(row=r_idx, column=0, padx=(0, 10), pady=2, sticky="nsew")
                        b = Button(teclado_frame, text="4", width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t="4": escribir(t))
                        b.grid(row=r_idx, column=1, padx=2, pady=2, sticky="nsew")
                    elif r_idx == 1 and c_idx == 1:
                        b = Button(teclado_frame, text="5", width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t="5": escribir(t))
                        b.grid(row=r_idx, column=2, padx=2, pady=2, sticky="nsew")
                    elif r_idx == 1 and c_idx == 2:
                        b = Button(teclado_frame, text="6", width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t="6": escribir(t))
                        b.grid(row=r_idx, column=3, padx=2, pady=2, sticky="nsew")
                        b_print = Button(teclado_frame, text="Imprimir", width=8, height=5, font=("Helvetica", 10, "bold"), bg="#4CAF50", fg="white", command=aceptar)
                        b_print.grid(row=r_idx, column=4, rowspan=2, padx=(10, 0), pady=2, sticky="nsew")
                    elif r_idx == 0:
                        b = Button(teclado_frame, text=txt, width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t=txt: escribir(t))
                        b.grid(row=r_idx, column=c_idx+1, padx=2, pady=2, sticky="nsew")
                    elif r_idx == 2:
                        b = Button(teclado_frame, text=txt, width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t=txt: escribir(t))
                        b.grid(row=r_idx, column=c_idx+1, padx=2, pady=2, sticky="nsew")
                    elif r_idx == 3:
                        b = Button(teclado_frame, text=txt, width=4, height=2, font=("Helvetica", 14, "bold"), command=lambda t=txt: escribir(t))
                        b.grid(row=r_idx, column=c_idx+1, padx=2, pady=2, sticky="nsew")
                        
            b_c = Button(teclado_frame, text="C", width=14, height=2, font=("Helvetica", 14, "bold"), command=lambda: escribir("C"))
            b_c.grid(row=4, column=1, columnspan=3, padx=2, pady=2, sticky="nsew")
            
            var_ajustar = BooleanVar(value=True)
            Checkbutton(dlg, text="Ajustar al área imprimible (recomendado)", variable=var_ajustar, font=("Helvetica", 11)).pack(anchor="center", pady=(15, 25), padx=15)
            
            dlg.wait_window()
        except Exception as e:
            messagebox.showerror("Imprimir", str(e))
    def _enviar_a_imprimir(self, path, printer_name, copies):
        try:
            import win32api
            params = f'"{printer_name}"'
            win32api.ShellExecute(0, "printto", path, params, ".", 0)
        except Exception: pass

    def generar_pdf_btn(self):
        try:
            data = self.recoger_datos()
            path = f"menu_{self._nombre_archivo(self.tipo_actual)}.pdf"
            generar_pdf(data, self.tipo_actual, path, textos=self.obtener_textos_idioma())
            messagebox.showinfo("PDF", f"Generado:\n{os.path.abspath(path)}")
            if os.name == "nt": os.startfile(path)
        except Exception as e: messagebox.showerror("PDF", str(e))

    def generar_html_btn(self):
        try:
            data = self.recoger_datos()
            path = f"menu_{self._nombre_archivo(self.tipo_actual)}.html"
            generar_html(data, self.tipo_actual, path, textos=self.obtener_textos_idioma())
            messagebox.showinfo("HTML", f"Generado:\n{os.path.abspath(path)}")
            if os.name == "nt": os.startfile(path)
        except Exception as e: messagebox.showerror("HTML", str(e))

    def _nombre_archivo(self, tipo):
        """Genera un nombre de archivo seguro basado en el nombre del menú."""
        nombre_menu = self.data["platos"].get(tipo, {}).get("nombre", tipo)
        # Limpiar el nombre para que sea válido en archivos
        nombre_limpio = nombre_menu.lower().replace(" ", "_").replace("-", "_")
        return nombre_limpio

    def _comprobar_solapamiento(self):
        """Comprueba si notas2 y fecha se solapan y avisa."""
        try:
            alineacion_notas2 = self.data["opciones"]["fuente_notas2"]["align"]
            alineacion_fecha = self.data["opciones"]["fuente_fecha"]["align"]
            if alineacion_notas2 == "right" and alineacion_fecha == "right":
                messagebox.showwarning(
                    "Aviso de solapamiento",
                    "El texto de notas2 y la fecha están ambos alineados a la derecha.\n"
                    "Se mostrará solo la fecha para evitar que se superpongan.\n"
                    "Cambia la alineación de notas2 a 'center' o 'left' si quieres verlo."
                )
        except Exception:
            pass
    def guardar_todo(self, todos=False):
        try:
            data = self.recoger_datos()
            guardar_datos(data)
            
            if todos:
                # Guardar todos los menús
                for t in self.data["platos"].keys():
                    base = self._nombre_archivo(t)
                    generar_pdf(data, t, f"menu_{base}.pdf", textos=self.obtener_textos_idioma())
                    generar_html(data, t, f"menu_{base}.html", textos=self.obtener_textos_idioma())
                    generar_md(data, t, f"menu_{base}.md", textos=self.obtener_textos_idioma())
                messagebox.showinfo("Guardado", "Todos los menús guardados correctamente.")
            else:
                # Guardar solo el menú activo
                t = self.tipo_actual
                base = self._nombre_archivo(t)
                generar_pdf(data, t, f"menu_{base}.pdf", textos=self.obtener_textos_idioma())
                generar_html(data, t, f"menu_{base}.html", textos=self.obtener_textos_idioma())
                generar_md(data, t, f"menu_{base}.md", textos=self.obtener_textos_idioma())
                nombre_visible = self.data["platos"].get(t, {}).get("nombre", t)
                messagebox.showinfo("Guardado", f"Menú '{nombre_visible}' guardado correctamente.")
        except Exception as e:
            messagebox.showerror("Guardar", str(e))
    def mandar_email(self):
        try:
            data = self.recoger_datos()
            path = f"menu_{self._nombre_archivo(self.tipo_actual)}.pdf"
            generar_pdf(data, self.tipo_actual, path, textos=self.obtener_textos_idioma())
            enviar_email(data, path)
        except Exception as e: messagebox.showerror("Email", str(e))

    def subir_web(self):
        try:
            from ftplib import FTP
            data = self.recoger_datos()
            cfg = data["web"]
            if not (cfg["ftp_host"] and cfg["ftp_user"]):
                messagebox.showwarning("FTP", "Configura FTP en Opciones.")
                return
            path_pdf = f"menu_{self._nombre_archivo(self.tipo_actual)}.pdf"
            path_html = f"menu_{self._nombre_archivo(self.tipo_actual)}.html"
            generar_pdf(data, self.tipo_actual, path_pdf, textos=self.obtener_textos_idioma())
            generar_html(data, self.tipo_actual, path_html, textos=self.obtener_textos_idioma())
            with FTP(cfg["ftp_host"]) as ftp:
                ftp.login(cfg["ftp_user"], cfg["ftp_pass"])
                if cfg["ftp_dir"] and cfg["ftp_dir"] != "/": ftp.cwd(cfg["ftp_dir"])
                for pth in (path_pdf, path_html):
                    with open(pth, "rb") as f:
                        ftp.storbinary(f"STOR {os.path.basename(pth)}", f)
            messagebox.showinfo("FTP", "PDF y HTML subidos.")
        except Exception as e: messagebox.showerror("FTP", str(e))

    def exportar_menu(self):
        try:
            data = self.recoger_datos()
            f = filedialog.asksaveasfilename(defaultextension=".json", initialfile=f"menu_{self.tipo_actual}_{data['fecha'].replace('/','-')}.json", filetypes=[("JSON", "*.json")])
            if not f: return
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=4)
            messagebox.showinfo("Exportar", f"Guardado:\n{f}")
        except Exception as e: messagebox.showerror("Exportar", str(e))

    def importar_menu(self):
        try:
            f = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
            if not f: return
            with open(f, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            data = merge_dicts(DEFAULT_DATA, data)
            self.data = data
            guardar_datos(self.data)
            self.cargar_en_ui()
            messagebox.showinfo("Importar", "Menú importado.")
        except Exception as e: messagebox.showerror("Importar", str(e))

    def abrir_opciones(self):
        VentanaOpciones(self.root, self)


if __name__ == "__main__":
    generar_idiomas_por_defecto()
    root = Tk()
    app = MenuApp(root)
    root.mainloop()