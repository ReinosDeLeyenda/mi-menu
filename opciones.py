# opciones.py
import json
import os
from tkinter import (
    Toplevel, Label, Entry, Button, Text, StringVar, IntVar, BooleanVar,
    Frame, Scrollbar, Canvas, messagebox, ttk, filedialog, colorchooser, Listbox
)

FUENTES_DISPONIBLES = [
    # Fuentes estándar de PDF (siempre disponibles)
    "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique",
    "Times-Roman", "Times-Bold", "Times-Italic", "Times-BoldItalic",
    "Courier", "Courier-Bold", "Courier-Oblique", "Courier-BoldOblique",
    # Fuentes del sistema (se registran en render.py)
    "Arial", "Arial-Bold", "Arial-Italic", "Arial-BoldItalic",
    "Arial-Black", "Arial-Black-Italic",
    "TimesNewRoman", "TimesNewRoman-Bold", "TimesNewRoman-Italic", "TimesNewRoman-BoldItalic",
    "MonotypeCorsiva", "MonotypeCorsiva-Bold", "MonotypeCorsiva-Italic", "MonotypeCorsiva-BoldItalic",
    "SitkaHeading", "SitkaHeading-Bold", "SitkaHeading-Italic", "SitkaHeading-BoldItalic",
]
ALINEACIONES = ["left", "center", "right"]

# Orden en el que se mostrarán las fuentes en Opciones
ORDEN_FUENTES = [
    "fuente_menu",
    "fuente_medio_menu",
    "fuente_titulo_platos",
    "fuente_platos",
    "fuente_salsa",
    "fuente_bebidas_incluidas",
    "fuente_bebidas_extras",
    "fuente_notas1",
    "fuente_notas2",
    "fuente_fecha",
]
TITULOS_CORTOS = ["plato1", "plato2", "pescados", "postres"]


class VentanaOpciones:
    def __init__(self, parent, app):
        self.app = app
        self.data = app.data
        self._backup_data = json.loads(json.dumps(app.data))
        self.win = Toplevel(parent)
        self.win.title("Opciones")
        self.win.geometry("525x630")
        self.win.resizable(False, False)
        self.win.protocol("WM_DELETE_WINDOW", self.cancelar)
        self.build()

    def build(self):
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            with open(os.path.join(base_dir, "idiomas.json"), "r", encoding="utf-8-sig") as f:
                idiomas_json = json.load(f)
            idioma = self.data.get("idioma_actual", "es")
            interfaz = idiomas_json.get(idioma, {}).get("interfaz", {})
        except Exception:
            interfaz = {}

        def t(key, default):
            return interfaz.get(key, default)

        contenedor = Frame(self.win)
        contenedor.pack(fill="both", expand=True, padx=10, pady=10)

        self.menu_col = Frame(contenedor, width=85)
        self.menu_col.pack(side="left", fill="y")
        self.menu_col.pack_propagate(False)

        self.panel = Frame(contenedor)
        self.panel.pack(side="right", fill="both", expand=True)

        # Contenido principal (ocupa el espacio restante)
        self.contenido = Frame(self.panel)
        self.contenido.pack(fill="both", expand=True)

        # Barra de botones justo debajo del contenido, con un margen superior
        barra = Frame(self.panel)
        barra.pack(fill="x", pady=(5, 10), padx=5)

        Button(barra, text=f"💾 {t('guardar', 'Guardar')}", width=12, height=1,
               font=("Helvetica", 10, "bold"), bg="#4CAF50", fg="white",
               command=self.guardar).pack(side="right")

        Button(barra, text=f"❌ {t('cancelar', 'Cancelar')}", width=12, height=1,
               font=("Helvetica", 10, "bold"), bg="#F44336", fg="white",
               command=self.cancelar).pack(side="right", padx=(0, 10))



        botones = [
            ("💰", t("precios", "Precios"), self.seccion_precios),
            ("📝", t("textos", "Textos"),  self.seccion_textos),
            ("🅰", t("fuentes", "Fuentes"), self.seccion_fuentes),
            ("🖼", t("logo", "Logo"),    self.seccion_logo),
            ("📧", t("email", "Email"),   self.seccion_email),
            ("☁",  t("ftp", "FTP/Web"), self.seccion_ftp),
            ("📋",  t("menus", "Menús"), self.seccion_menus),
        ]
        for icono, texto, cmd in botones:
            cont = Frame(self.menu_col, width=82, height=82, bd=1, relief="ridge")
            cont.pack(pady=4)
            cont.pack_propagate(False)
            Label(cont, text=icono, font=("Segoe UI Emoji", 18)).pack(pady=(4, 0))
            Label(cont, text=texto, font=("Helvetica", 8, "bold")).pack()
            for w in cont.winfo_children():
                w.bind("<Button-1>", lambda e, c=cmd: c())
            cont.bind("<Button-1>", lambda e, c=cmd: c())

        self.precio_vars = {}
        self.fixed_vars = {}
        self.fixed_texts = {}
        self.estilo_vars = {}
        self.email_vars = {}
        self.ftp_vars = {}
        self.logo_var = StringVar(value=self.data.get("imagen", ""))
        self._campo_precio_activo = None

        self.seccion_precios()

    def limpiar_contenido(self):
        for w in self.contenido.winfo_children():
            w.destroy()
        self.precio_vars = {}
        self.fixed_vars = {}
        self.fixed_texts = {}
        self.estilo_vars = {}
        self.email_vars = {}
        self.ftp_vars = {}

    def cancelar(self):
        # Comprobar si hay conflicto antes de cancelar (por si el usuario quiere cambiarlo)
        try:
            self._comprobar_conflicto_pie()
        except Exception:
            pass
        
        if hasattr(self, "_backup_data"):
            self.app.data = self._backup_data
            self.app.programar_preview()
        self.win.destroy()

    def _scroll_frame(self, parent):
        canvas = Canvas(parent)
        scroll = Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = Frame(canvas)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0], width=event.width)
        canvas.bind("<Configure>", on_canvas_configure)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return inner

    # ---------- MENÚS ----------
    def seccion_menus(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Tipos de Menú", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        
        frame_lista = Frame(self.contenido)
        frame_lista.pack(fill="x", pady=5)
        Label(frame_lista, text="Menús disponibles:", font=("Helvetica", 11, "bold")).pack(side="left")
        
        self.lista_menus = Listbox(frame_lista, height=6, width=30, font=("Helvetica", 11))
        self.lista_menus.pack(side="left", padx=5, fill="x", expand=True)
        
        for k, v in self.data["platos"].items():
            self.lista_menus.insert("end", v.get("nombre", k))
            
        frame_add = Frame(self.contenido)
        frame_add.pack(fill="x", pady=15)
        Label(frame_add, text="Nuevo menú:", font=("Helvetica", 11, "bold")).pack(side="left")
        self.nuevo_menu_nombre = StringVar()
        Entry(frame_add, textvariable=self.nuevo_menu_nombre, width=20, font=("Helvetica", 11)).pack(side="left", padx=5)
        
        def añadir_menu():
            nombre = self.nuevo_menu_nombre.get().strip()
            if not nombre: return
            clave = nombre.lower().replace(" ", "_").replace("-", "_")
            if clave in self.data["platos"]:
                messagebox.showwarning("Menú", "Ya existe un menú con ese nombre.")
                return
            from menu_app import bloque_platos_defecto
            nuevo = bloque_platos_defecto()
            nuevo["nombre"] = nombre
            self.data["platos"][clave] = nuevo
            self.lista_menus.insert("end", nombre)
            self.nuevo_menu_nombre.set("")
            self.app.guardar_datos()
            messagebox.showinfo("Menú", f"Menú '{nombre}' creado.")
            
        Button(frame_add, text="Añadir", bg="#4CAF50", fg="white", command=añadir_menu).pack(side="left", padx=5)

        frame_del = Frame(self.contenido)
        frame_del.pack(fill="x", pady=5)
        
        def eliminar_menu():
            sel = self.lista_menus.curselection()
            if not sel: return
            idx = sel[0]
            nombre = self.lista_menus.get(idx)
            clave_borrar = None
            for k, v in self.data["platos"].items():
                if v.get("nombre") == nombre:
                    clave_borrar = k
                    break
            if not clave_borrar: return
            if len(self.data["platos"]) <= 1:
                messagebox.showwarning("Menú", "No se puede borrar el último menú.")
                return
            resp = messagebox.askyesno("Eliminar menú", f"¿Seguro que quieres borrar el menú '{nombre}'?")
            if not resp: return
            del self.data["platos"][clave_borrar]
            self.lista_menus.delete(idx)
            self.app.guardar_datos()
            messagebox.showinfo("Menú", f"Menú '{nombre}' eliminado.")

        Button(frame_del, text="🗑️ Eliminar seleccionado", bg="#F44336", fg="white", command=eliminar_menu).pack(anchor="w")

    # ---------- PRECIOS ----------
    def seccion_precios(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Precios del menú", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        main_frame = Frame(self.contenido); main_frame.pack(anchor="nw", fill="y", padx=(20, 0))
        for key, label in [("menu", "Menú (€)"), ("medio_menu", "Medio menú (€)"), ("refrescos", "Refresco (€)"), ("vino_sidra", "Vino / Sidra (€)"), ("botella_agua", "Botella de agua (€)")]:
            r = Frame(main_frame); r.pack(fill="x", pady=4)
            Label(r, text=label, width=22, anchor="w", font=("Helvetica", 11)).pack(side="left")
            sv = StringVar(value=self.data["precios"].get(key, ""))
            sv.trace_add("write", lambda *a, k=key, v=sv: self._precio_live(k, v))
            ent = Entry(r, textvariable=sv, width=12, font=("Helvetica", 12))
            ent.pack(side="left")
            ent.bind("<FocusIn>", lambda e, v=sv, w=ent: self._set_campo_activo(v, w))
            self.precio_vars[key] = sv
        # Label de "Teclado numérico" eliminado
        grid = Frame(main_frame); grid.pack(anchor="w", pady=(10, 0))
        teclas = [["7", "8", "9"], ["4", "5", "6"], ["1", "2", "3"], [",", "0", "←"], ["C", "OK"]]
        def escribir(txt):
            if not self._campo_precio_activo: return
            var, widget = self._campo_precio_activo
            actual = var.get()
            if txt == "←": var.set(actual[:-1])
            elif txt == "C": var.set("")
            elif txt == "OK":
                self.win.focus_set()
                self._campo_precio_activo = None
                return
            else: var.set(actual + txt)
            widget.focus_set()
            self._campo_precio_activo = (var, widget)
        for fila_idx, fila in enumerate(teclas):
            for col_idx, txt in enumerate(fila):
                b = Button(grid, text=txt, width=6, height=2, font=("Helvetica", 14, "bold"), command=lambda t=txt: escribir(t))
                if txt == "OK": b.grid(row=fila_idx, column=col_idx, columnspan=2, padx=3, pady=3, sticky="nsew")
                else: b.grid(row=fila_idx, column=col_idx, padx=3, pady=3, sticky="nsew")
        for c in range(3): grid.columnconfigure(c, weight=1)
        # Label de "Toca un campo..." eliminado

    def _precio_live(self, key, var):
        self.data["precios"][key] = var.get().strip().upper()
        try: self.app.programar_preview()
        except Exception: pass

    def _set_campo_activo(self, var, widget):
        self._campo_precio_activo = (var, widget)

    # ---------- TEXTOS ----------
    def seccion_textos(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Textos fijos", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        inner = self._scroll_frame(self.contenido)
        visibles = list(self.data["textos_fijos"].keys())
        cortos = [k for k in TITULOS_CORTOS if k in visibles]
        largos = [k for k in visibles if k not in TITULOS_CORTOS]
        Label(inner, text="Títulos de sección", font=("Helvetica", 11, "bold")).pack(anchor="w", padx=10, pady=(6, 4))
        for k in cortos:
            r = Frame(inner); r.pack(fill="x", padx=10, pady=3)
            Label(r, text=k, width=20, anchor="w").pack(side="left")
            sv = StringVar(value=self.data["textos_fijos"][k])
            sv.trace_add("write", lambda *a, kk=k, vv=sv: self.data["textos_fijos"].__setitem__(kk, vv.get().strip().upper()))
            Entry(r, textvariable=sv).pack(side="left", fill="x", expand=True)
            self.fixed_vars[k] = sv
        Label(inner, text="Textos largos (multilínea)", font=("Helvetica", 11, "bold")).pack(anchor="w", padx=10, pady=(12, 4))
        for k in largos:
            grp = Frame(inner); grp.pack(fill="x", padx=10, pady=6)
            Label(grp, text=k, font=("Helvetica", 10, "bold"), anchor="w").pack(anchor="w")
            t = Text(grp, height=3, width=50, wrap="word", font=("Helvetica", 10), highlightthickness=0, relief="solid", bd=1)
            t.insert("1.0", self.data["textos_fijos"][k])
            t.pack(fill="x", expand=True)
            t.bind("<KeyRelease>", lambda e, kk=k, tt=t: self.data["textos_fijos"].__setitem__(kk, tt.get("1.0", "end").strip().upper()))
            self.fixed_texts[k] = t

    # ---------- FUENTES ----------
    def seccion_fuentes(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Fuentes y colores por bloque", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        inner = self._scroll_frame(self.contenido)
        
        def actualizar_preview(*args):
            """Vuelca los valores actuales a self.data y refresca la vista previa sin guardar a disco."""
            for k, vars_ in self.estilo_vars.items():
                try: size = int(vars_["size"].get())
                except Exception: size = 11
                self.data["opciones"][k] = {
                    "font": vars_["font"].get(),
                    "size": size,
                    "bold": bool(vars_["bold"].get()),
                    "italic": bool(vars_["italic"].get()),
                    "underline": bool(vars_.get("underline").get()) if vars_.get("underline") else False,
                    "align": vars_["align"].get(),
                    "color": vars_.get("color").get() if vars_.get("color") else "#000000",
                }
            try:
                self.app.programar_preview()
            except Exception:
                pass

        # Recorrer las fuentes en el orden predefinido, y luego las que falten
        claves_ordenadas = [k for k in ORDEN_FUENTES if k in self.data["opciones"]]
        # Añadir al final las que estén en el JSON pero no en la lista (por si el usuario añade nuevas)
        for k in self.data["opciones"].keys():
            if k not in claves_ordenadas:
                claves_ordenadas.append(k)
        
        for key in claves_ordenadas:
            cfg = self.data["opciones"][key]
            grp = Frame(inner, bd=1, relief="groove", padx=10, pady=6, bg="#f0f0f0")
            grp.pack(fill="x", padx=5, pady=4)
            Label(grp, text=key, font=("Helvetica", 10, "bold"), bg="#f0f0f0").pack(anchor="w", pady=(0, 6))
            
            fv = StringVar(value=cfg.get("font", "Helvetica"))
            sv = IntVar(value=cfg.get("size", 11))
            bv = BooleanVar(value=cfg.get("bold", False))
            iv = BooleanVar(value=cfg.get("italic", False))
            uv = BooleanVar(value=cfg.get("underline", False))
            av = StringVar(value=cfg.get("align", "center"))
            cv = StringVar(value=cfg.get("color", "#000000"))
            
            # Añadir trazas para actualizar en vivo
            fv.trace_add("write", actualizar_preview)
            sv.trace_add("write", actualizar_preview)
            bv.trace_add("write", actualizar_preview)
            iv.trace_add("write", actualizar_preview)
            uv.trace_add("write", actualizar_preview)
            av.trace_add("write", actualizar_preview)
            cv.trace_add("write", actualizar_preview)

            f1 = Frame(grp, bg="#f0f0f0"); f1.pack(fill="x", pady=(0, 4))
            Label(f1, text="Fuente:", bg="#f0f0f0").pack(side="left")
            ttk.Combobox(f1, textvariable=fv, values=FUENTES_DISPONIBLES, width=10, state="readonly").pack(side="left", padx=(2, 15))
            Label(f1, text="Align:", bg="#f0f0f0").pack(side="left")
            ttk.Combobox(f1, textvariable=av, values=ALINEACIONES, width=8, state="readonly").pack(side="left", padx=(2, 20))
            Label(f1, text="Tamaño:", bg="#f0f0f0").pack(side="left")
            Entry(f1, textvariable=sv, width=4).pack(side="left", padx=2)
            
            f2 = Frame(grp, bg="#f0f0f0"); f2.pack(fill="x")
            ttk.Checkbutton(f2, text="Bold", variable=bv).pack(side="left", padx=(0, 10))
            ttk.Checkbutton(f2, text="Italic", variable=iv).pack(side="left", padx=(0, 10))
            ttk.Checkbutton(f2, text="Subrayado", variable=uv).pack(side="left", padx=(0, 20))
            Label(f2, text="Color:", bg="#f0f0f0").pack(side="left")
            swatch = Label(f2, text="    ", bg=cv.get(), bd=1, relief="solid")
            swatch.pack(side="left", padx=5)
            
            def elegir_color(var=cv, sw=swatch):
                _, hexval = colorchooser.askcolor(color=var.get())
                if hexval:
                    var.set(hexval)
                    sw.configure(bg=hexval)
                    
            Button(f2, text="…", width=2, command=elegir_color).pack(side="left")
            
            self.estilo_vars[key] = {"font": fv, "size": sv, "bold": bv, "italic": iv, "underline": uv, "align": av, "color": cv}
    # ---------- LOGO ----------
    def seccion_logo(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Logo / Imagen", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        r = Frame(self.contenido); r.pack(fill="x", padx=10, pady=6)
        Label(r, text="Ruta:", width=8).pack(side="left")
        self.logo_var = StringVar(value=self.data.get("imagen", ""))
        self.logo_var.trace_add("write", lambda *a: self.data.__setitem__("imagen", self.logo_var.get().strip()))
        Entry(r, textvariable=self.logo_var).pack(side="left", fill="x", expand=True)
        Button(r, text="...", width=4, command=self.elegir_logo).pack(side="left", padx=4)
        Label(self.contenido, text="(se incluye en el PDF y en el HTML)", font=("Helvetica", 9, "italic")).pack(anchor="w", padx=10, pady=(4, 0))
        Button(self.contenido, text="Quitar logo", command=lambda: self.logo_var.set("")).pack(anchor="w", padx=10, pady=10)
    def elegir_logo(self):
        import shutil
        p = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg")])
        if not p:
            return
        
        # Copiar la imagen a la carpeta de la aplicación como "logo.png" (o su extensión)
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            ext = os.path.splitext(p)[1].lower() or ".png"
            destino = os.path.join(base_dir, "logo" + ext)
            shutil.copy2(p, destino)
            # Guardar solo el nombre del archivo (relativo) en el JSON
            self.logo_var.set("logo" + ext)
            messagebox.showinfo("Logo", f"Logo copiado a la carpeta de la aplicación:\n{os.path.basename(destino)}")
        except Exception as e:
            # Si falla la copia, guardamos la ruta absoluta como fallback
            self.logo_var.set(p)
            messagebox.showwarning("Logo", f"No se pudo copiar el logo, se usará la ruta original:\n{e}")

    # ---------- EMAIL ----------
    def seccion_email(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Configuración de Email (SMTP)", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        for k in ["smtp_server", "smtp_port", "remitente", "password", "destinatario"]:
            r = Frame(self.contenido); r.pack(fill="x", padx=10, pady=4)
            Label(r, text=k, width=14, anchor="w").pack(side="left")
            v = StringVar(value=str(self.data["email"].get(k, "")))
            v.trace_add("write", lambda *a, kk=k, vv=v: self.data["email"].__setitem__(kk, vv.get().strip()))
            Entry(r, textvariable=v, show="*" if k == "password" else "").pack(side="left", fill="x", expand=True)
            self.email_vars[k] = v

    # ---------- FTP / FTPS / SFTP ----------
    def seccion_ftp(self):
        self.limpiar_contenido()
        Label(self.contenido, text="Conexión FTP / FTPS / SFTP", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))
        r0 = Frame(self.contenido); r0.pack(fill="x", padx=10, pady=4)
        Label(r0, text="Protocolo:", width=14, anchor="w").pack(side="left")
        proto_var = StringVar(value=str(self.data["web"].get("protocolo", "FTP")))
        proto_var.trace_add("write", lambda *a, vv=proto_var: self.data["web"].__setitem__("protocolo", vv.get()))
        ttk.Combobox(r0, textvariable=proto_var, values=["FTP", "FTPS", "SFTP"], width=12, state="readonly").pack(side="left")
        self.ftp_vars["protocolo"] = proto_var
        campos = [("ftp_host", "Host:"), ("ftp_port", "Puerto:"), ("ftp_user", "Usuario:"), ("ftp_pass", "Contraseña:"), ("ftp_dir", "Directorio:"), ("ftp_key", "Clave SSH:")]
        for k, label in campos:
            r = Frame(self.contenido); r.pack(fill="x", padx=10, pady=4)
            Label(r, text=label, width=14, anchor="w").pack(side="left")
            v = StringVar(value=str(self.data["web"].get(k, "")))
            v.trace_add("write", lambda *a, kk=k, vv=v: self.data["web"].__setitem__(kk, vv.get().strip()))
            Entry(r, textvariable=v, show="*" if k == "ftp_pass" else "").pack(side="left", fill="x", expand=True)
            if k == "ftp_key":
                Button(r, text="…", width=3, command=lambda vv=v: self._elegir_clave(vv)).pack(side="left", padx=(4, 0))
            self.ftp_vars[k] = v
    def _elegir_clave(self, var):
        p = filedialog.askopenfilename(filetypes=[("Clave SSH", "*.*")])
        if p: var.set(p)

    # ---------- GUARDAR ----------
    def _comprobar_conflicto_pie(self):
        """Avisa si notas2 y fecha están en el mismo lado."""
        try:
            # Leer valores actuales de los controles (no del JSON)
            notas2_align = None
            fecha_align = None
            if "fuente_notas2" in self.estilo_vars:
                notas2_align = self.estilo_vars["fuente_notas2"]["align"].get()
            if "fuente_fecha" in self.estilo_vars:
                fecha_align = self.estilo_vars["fuente_fecha"]["align"].get()
            
            if notas2_align and fecha_align and notas2_align == fecha_align:
                messagebox.showwarning(
                    "Conflicto en el pie de página",
                    f"Notas2 y la fecha están ambos alineados a '{notas2_align}'.\n"
                    "Para evitar que se solapen, la fecha se mostrará justo debajo\n"
                    "del texto de notas2."
                )
        except Exception:
            pass
    def guardar(self):
        for k, sv in self.precio_vars.items():
            self.data["precios"][k] = sv.get().strip().upper()
        for k, sv in self.fixed_vars.items():
            self.data["textos_fijos"][k] = sv.get().strip().upper()
        for k, t in self.fixed_texts.items():
            self.data["textos_fijos"][k] = t.get("1.0", "end").strip().upper()
        for k, vars_ in self.estilo_vars.items():
            try: size = int(vars_["size"].get())
            except Exception: size = 11
            self.data["opciones"][k] = {
                "font": vars_["font"].get(), "size": size, "bold": bool(vars_["bold"].get()),
                "italic": bool(vars_["italic"].get()), "underline": bool(vars_.get("underline").get()) if vars_.get("underline") else False,
                "align": vars_["align"].get(), "color": vars_.get("color").get() if vars_.get("color") else "#000000",
            }
        self.data["imagen"] = self.logo_var.get().strip()
        for k, v in self.email_vars.items():
            self.data["email"][k] = v.get().strip()
        for k, v in self.ftp_vars.items():
            if k == "protocolo": self.data["web"]["protocolo"] = v.get()
            else: self.data["web"][k] = v.get().strip()
        self.app.guardar_datos()
        self.app.programar_preview()
        messagebox.showinfo("Opciones", "Guardado.")
        self.win.destroy()