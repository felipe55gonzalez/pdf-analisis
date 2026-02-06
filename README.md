PDF Integrity Auditor
=====================

Herramienta forense desarrollada en Python para el análisis de integridad y detección de manipulación en documentos PDF. Esta aplicación permite identificar discrepancias técnicas, metadatos ocultos y contenido recuperado de capas subyacentes.

Características Principales
---------------------------

-   **Detección de Texto Oculto:** Identifica y extrae texto que ha sido cubierto intencionalmente por parches o formas vectoriales blancas.

-   **Análisis de Estructura Incremental:** Detecta si el archivo ha sido guardado múltiples veces conservando versiones anteriores en su historial de objetos (Incremental Updates).

-   **Auditoría de Metadatos y XMP:** Compara los metadatos estándar con el bloque XML interno (XMP) para encontrar huellas de software de edición no declarado.

-   **Detección de Scripts:** Identifica objetos JavaScript embebidos que podrían alterar la visualización del documento.

-   **Consistencia Tipográfica:** Analiza la variedad de fuentes para detectar inserciones manuales de texto ajenas al origen del documento.

Requisitos
----------

Para ejecutar esta herramienta, es necesario tener instalado Python 3.x y las siguientes librerías:

-   **PyMuPDF (fitz):** Para el motor de análisis PDF.

-   **python-dotenv:** Para la gestión de configuraciones externas.

Instalación de dependencias:

```
pip install pymupdf python-dotenv

```

Instalación y Uso
-----------------

1.  Clona este repositorio o descarga el código fuente.

2.  Crea un archivo `.env` en el directorio raíz para configurar los umbrales de riesgo:

    ```
    HIGH_RISK_THRESHOLD=60
    MEDIUM_RISK_THRESHOLD=30

    ```

3.  Ejecuta la aplicación:

    ```
    python pdf_auditor.py

    ```

4.  Carga el documento PDF que deseas analizar y revisa el reporte en la pestaña de "Análisis Forense".

Consideraciones Técnicas
------------------------

Este software utiliza el motor PyMuPDF para inspeccionar el árbol de objetos XREF. Es capaz de recuperar cadenas de texto incluso si no son visibles en el renderizado estándar del PDF, siempre que el objeto original no haya sido purgado o re-escrito completamente.

Licencia
--------

Este proyecto se distribuye bajo la licencia MIT.