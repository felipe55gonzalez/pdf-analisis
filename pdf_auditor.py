import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import fitz  # PyMuPDF
import datetime
import os
import re
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class PDFAuditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Integrity Auditor - Análisis Forense")
        self.root.geometry("1100x850")
        self.root.configure(bg="#f5f5f7")

        # Configuración desde .env
        self.high_risk_threshold = int(os.getenv("HIGH_RISK_THRESHOLD", 60))
        self.medium_risk_threshold = int(os.getenv("MEDIUM_RISK_THRESHOLD", 30))

        self.last_analysis_report = ""
        self.setup_ui()

    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#2c3e50", height=80)
        header.pack(fill="x")
        
        tk.Label(header, text="AUDITORÍA DE INTEGRIDAD DOCUMENTAL PDF", font=("Helvetica", 18, "bold"), 
                 fg="white", bg="#2c3e50").pack(pady=20)

        # Main Container
        container = tk.Frame(self.root, bg="#f5f5f7")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        # Barra de Herramientas
        toolbar = tk.Frame(container, bg="#f5f5f7")
        toolbar.pack(fill="x", pady=5)
        
        self.select_btn = tk.Button(toolbar, text="📁 Cargar Documento", 
                                   command=self.load_pdf, font=("Helvetica", 10, "bold"), 
                                   bg="#3498db", fg="white", padx=15, pady=8, relief="flat", cursor="hand2")
        self.select_btn.pack(side="left")

        self.export_btn = tk.Button(toolbar, text="💾 Exportar Reporte", 
                                   command=self.export_report, font=("Helvetica", 10, "bold"), 
                                   bg="#27ae60", fg="white", padx=15, pady=8, relief="flat", cursor="hand2", state="disabled")
        self.export_btn.pack(side="left", padx=10)

        self.file_label = tk.Label(toolbar, text="Ningún archivo seleccionado", 
                                  font=("Helvetica", 10, "italic"), bg="#f5f5f7", fg="#7f8c8d")
        self.file_label.pack(side="left", padx=10)

        # Tarjetas de Resumen
        summary_frame = tk.Frame(container, bg="#f5f5f7")
        summary_frame.pack(fill="x", pady=10)

        self.create_card(summary_frame, "RIESGO DETECTADO", "risk_val")
        self.create_card(summary_frame, "RE-GUARDADOS", "edit_val")
        self.create_card(summary_frame, "OBJETOS JS", "js_val")

        # Pestañas
        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)

        self.tab_report = tk.Frame(self.notebook, bg="white")
        self.report_text = self.create_text_area(self.tab_report)
        self.notebook.add(self.tab_report, text=" 🛡️ Análisis Forense ")

        self.tab_meta = tk.Frame(self.notebook, bg="white")
        self.meta_text = self.create_text_area(self.tab_meta)
        self.notebook.add(self.tab_meta, text=" 📄 Propiedades Técnicas ")

    def create_card(self, parent, title, attr_name):
        card = tk.Frame(parent, bg="white", highlightbackground="#dcdde1", highlightthickness=1, padx=15, pady=15)
        card.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(card, text=title, font=("Helvetica", 8, "bold"), bg="white", fg="#7f8c8d").pack()
        label = tk.Label(card, text="--", font=("Helvetica", 18, "bold"), bg="white", fg="#2f3640")
        label.pack(pady=5)
        setattr(self, attr_name, label)

    def create_text_area(self, parent):
        text_area = tk.Text(parent, font=("Consolas", 10), wrap="word", bg="white", relief="flat", padx=15, pady=15)
        text_area.pack(fill="both", expand=True)
        scrollbar = ttk.Scrollbar(text_area, orient="vertical", command=text_area.yview)
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        return text_area

    def parse_pdf_date(self, date_str):
        if not date_str or not isinstance(date_str, str): return "Desconocida"
        try:
            clean_date = date_str.replace("D:", "").split('+')[0].split('-')[0][:14]
            dt = datetime.datetime.strptime(clean_date, "%Y%m%d%H%M%S")
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except: return date_str

    def log_report(self, message):
        self.report_text.insert(tk.END, message + "\n")
        self.last_analysis_report += message + "\n"

    def log_meta(self, key, value):
        self.meta_text.insert(tk.END, f"{key.upper():<25}: {value}\n")

    def load_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("Archivos PDF", "*.pdf")])
        if not path: return
        
        self.file_label.config(text=os.path.basename(path))
        self.report_text.delete('1.0', tk.END)
        self.meta_text.delete('1.0', tk.END)
        self.last_analysis_report = ""
        self.analyze_pdf(path)
        self.export_btn.config(state="normal")

    def export_report(self):
        if not self.last_analysis_report: return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Archivo de texto", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.last_analysis_report)
            messagebox.showinfo("Éxito", "Reporte exportado correctamente.")

    def analyze_pdf(self, path):
        try:
            doc = fitz.open(path)
            risk_points = 0
            findings = []
            
            # --- METADATOS TÉCNICOS ---
            metadata = doc.metadata
            self.log_meta("Archivo", os.path.basename(path))
            self.log_meta("Tamaño", f"{os.path.getsize(path) / 1024:.2f} KB")
            
            c_date = self.parse_pdf_date(metadata.get('creationDate'))
            m_date = self.parse_pdf_date(metadata.get('modDate'))
            
            self.log_meta("Fecha de Creación", c_date)
            self.log_meta("Fecha de Modificación", m_date)
            self.log_meta("Productor PDF", metadata.get('producer', 'N/A'))
            self.log_meta("Creador", metadata.get('creator', 'N/A'))
            self.log_meta("Formato", metadata.get('format', 'N/A'))
            
            # --- AUDITORÍA FORENSE ---
            self.log_report(f"AUDITORÍA REALIZADA: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self.log_report("="*60 + "\n")

            # 1. Análisis de Objetos y JS
            js_count = 0
            try:
                xref_total = doc.xref_length if hasattr(doc, "xref_length") else (doc.xref_count() if callable(doc.xref_count) else doc.xref_count)
                for i in range(1, int(xref_total)):
                    obj_str = doc.xref_object(i)
                    if "/JS" in obj_str or "/JavaScript" in obj_str:
                        js_count += 1
            except: pass
            
            self.js_val.config(text=str(js_count), fg="#c0392b" if js_count > 0 else "#27ae60")
            if js_count > 0:
                risk_points += 45
                findings.append(f"⚠️ CRÍTICO: El documento contiene {js_count} objetos JavaScript.\n   EXPLICACIÓN: Los documentos estándar no suelen contener código ejecutable. Esto puede usarse para alterar dinámicamente el contenido visual.")

            # 2. Análisis de Metadatos XMP
            xmp_metadata = doc.get_xml_metadata()
            if xmp_metadata:
                creator_tool_match = re.search(r'<xmp:CreatorTool>(.*?)</xmp:CreatorTool>', xmp_metadata)
                creator_tool = creator_tool_match.group(1) if creator_tool_match else "No especificada"
                self.log_meta("Herramienta XMP", creator_tool)
                
                if "adobe" in creator_tool.lower() and "adobe" not in str(metadata.get('producer', '')).lower():
                    risk_points += 20
                    findings.append(f"⚠️ AVISO: Discrepancia en metadatos XMP.\n   EXPLICACIÓN: Se detectó rastro del software '{creator_tool}' en capas internas que no coinciden con el origen declarado del archivo.")
            else:
                self.log_meta("XMP Metadata", "No presente")

            # 3. Estructura de Bytes (Incremental)
            with open(path, 'rb') as f:
                raw_bytes = f.read()
                trailers = raw_bytes.count(b'trailer')
                self.edit_val.config(text=str(trailers - 1))
                if trailers > 1:
                    risk_points += 30
                    findings.append(f"⚠️ ALTO: {trailers - 1} actualizaciones incrementales detectadas.\n   EXPLICACIÓN: El archivo conserva un historial de versiones previas. El documento original fue modificado y re-guardado conservando los datos anteriores ocultos en los bytes del archivo.")

            # 4. Análisis de Software Productor
            producer = str(metadata.get('producer', '')).lower()
            suspicious_tools = ['ilovepdf', 'smallpdf', 'nitro', 'foxit', 'canva', 'online-convert', 'sejdapdf', 'pdf2go']
            for tool in suspicious_tools:
                if tool in producer:
                    risk_points += 40
                    findings.append(f"⚠️ CRÍTICO: Uso detectado de '{tool}'.\n   EXPLICACIÓN: Este software es una herramienta de edición externa común para alterar archivos PDF ya generados.")

            # 5. Parches y Recuperación de Texto
            parches_sospechosos = 0
            texto_recuperado_por_pagina = {}
            
            for page_num, page in enumerate(doc):
                page_rect = page.rect
                words = page.get_text("words") 
                drawings = page.get_drawings()
                
                for item in drawings:
                    if item.get('fill') == (1.0, 1.0, 1.0):
                        rect = item['rect']
                        area_ratio = (rect.width * rect.height) / (page_rect.width * page_rect.height)
                        
                        if 0.0001 < area_ratio < 0.1:
                            parches_sospechosos += 1
                            palabras_en_zona = []
                            for w in words:
                                if rect.intersects(fitz.Rect(w[:4])):
                                    palabras_en_zona.append(w[4])
                            
                            if palabras_en_zona:
                                p_num = page_num + 1
                                if p_num not in texto_recuperado_por_pagina:
                                    texto_recuperado_por_pagina[p_num] = []
                                texto_recuperado_por_pagina[p_num].append(" ".join(palabras_en_zona))

            if parches_sospechosos > 0:
                msg = f"⚠️ SOSPECHOSO: {parches_sospechosos} parches blancos detectados."
                if texto_recuperado_por_pagina:
                    risk_points += 55
                    msg += "\n   ❌ CRÍTICO: ¡TEXTO RECUPERADO BAJO LOS PARCHES!\n   Contenido original detectado:\n"
                    for p, textos in texto_recuperado_por_pagina.items():
                        for t in textos:
                            msg += f"   • [Página {p}]: \"{t}\"\n"
                    msg += "   EXPLICACIÓN: Se encontraron datos que han sido cubiertos visualmente por formas blancas pero que aún residen en el código del archivo."
                else:
                    risk_points += 25
                    msg += "\n   EXPLICACIÓN: Se detectaron formas vectoriales blancas usadas comúnmente para ocultar información original."
                findings.append(msg)

            # 6. Integridad de Fuentes
            all_fonts = []
            for page in doc:
                for f in page.get_fonts(): all_fonts.append(f[3])
            unique_fonts = list(set(all_fonts))
            if len(unique_fonts) > 6:
                risk_points += 15
                findings.append(f"⚠️ AVISO: Inconsistencia tipográfica ({len(unique_fonts)} fuentes).\n   EXPLICACIÓN: El uso de múltiples familias de fuentes en un mismo documento técnico sugiere inserciones manuales posteriores a su creación.")

            # Resultados
            self.log_report("RESULTADOS DEL ANÁLISIS:")
            if not findings:
                self.log_report("✅ No se detectaron anomalías evidentes en la estructura técnica del documento.")
            else:
                for f in findings:
                    self.log_report(f + "\n")

            # UI de Riesgo
            if risk_points >= self.high_risk_threshold:
                self.risk_val.config(text="CRÍTICO", fg="#c0392b")
            elif risk_points >= self.medium_risk_threshold:
                self.risk_val.config(text="MEDIO", fg="#e67e22")
            else:
                self.risk_val.config(text="BAJO", fg="#27ae60")

            self.log_report(f"PUNTUACIÓN DE RIESGO: {risk_points}/100")
            doc.close()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo completar el análisis: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFAuditorApp(root)
    root.mainloop()