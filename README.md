# EmprendeNica — MVP

Sistema web MVP para ayudar a pequeños emprendedores a organizar y mostrar sus productos en un catálogo sencillo.

## 1. Problema

Muchos emprendedores tienen productos de calidad, pero les cuesta llegar a más clientes porque vender únicamente mediante redes sociales puede resultar desordenado. EmprendeNica centraliza un catálogo básico con productos, precios y stock.

## 2. Tecnologías utilizadas

- Python 3
- Flask
- SQLite
- HTML5
- CSS3
- Git y GitHub

## 3. Funcionalidades del MVP

- Inicio de sesión.
- Tres roles: Administrador, Usuario y Auditor.
- Visualización del catálogo.
- Registro de productos.
- Eliminación de productos.
- Registro de auditoría.
- Base de datos SQLite.
- Interfaz navegable y adaptable a celular.

## 4. Instalación

1. Instalar Python 3.
2. Abrir una terminal dentro de esta carpeta.
3. Crear un entorno virtual:

```bash
python -m venv venv
```

4. Activarlo:

**Windows**
```bash
venv\Scripts\activate
```

**Linux/macOS**
```bash
source venv/bin/activate
```

5. Instalar dependencias:

```bash
pip install -r requirements.txt
```

6. Ejecutar:

```bash
python app.py
```

7. Abrir en el navegador:

`http://127.0.0.1:5000`

## 5. Usuarios de demostración

| Rol | Usuario | Contraseña |
|---|---|---|
| Administrador | admin | admin123 |
| Usuario | vendedor | 123456 |
| Auditor | auditor | 123456 |

> Para una versión real, las contraseñas deben almacenarse con hash y nunca como texto plano.

## 6. Roles y permisos

### Administrador
- Ver productos.
- Crear productos.
- Eliminar cualquier producto.
- Consultar auditoría.

### Usuario
- Ver productos.
- Crear productos.
- Eliminar sus propios productos.

### Auditor
- Ver productos.
- Consultar el registro de auditoría.
- No puede modificar productos.

## 7. GitHub y control de versiones

Crear el repositorio en GitHub y ejecutar:

```bash
git init
git add .
git commit -m "feat: estructura inicial del MVP"
git branch -M main
git remote add origin URL_DEL_REPOSITORIO
git push -u origin main
```

Después realizar cambios y demostrar:

```bash
git add .
git commit -m "feat: agregar catalogo de productos"
git push
git pull
```

Para la evidencia de la entrega se recomienda tomar capturas de:
1. Repositorio en GitHub.
2. Historial de commits.
3. Terminal mostrando `git push`.
4. Terminal mostrando `git pull`.

## 8. Evidencia de ejecución

Grabar un video corto mostrando:

1. Inicio de sesión como Administrador.
2. Catálogo.
3. Creación de un producto.
4. Eliminación de un producto.
5. Inicio de sesión como Auditor.
6. Consulta del registro de auditoría.
7. Navegación entre las pantallas.

## 9. Entregables

- README técnico: este archivo.
- Diagrama ER: `docs/diagrama_ER.md`.
- Interfaz y desarrollo: carpeta `templates/` y `static/`.
- Control de versiones: repositorio GitHub.
- Seguridad y buenas prácticas: roles, permisos y auditoría.
- Ejecución: `app.py`, `requirements.txt` y `database/schema.sql`.

## 10. Nota para la presentación

La aplicación se presenta como un **MVP académico**. La prioridad es demostrar que el flujo principal funciona y que se cumplen los requisitos de base de datos, interfaz, control de versiones, roles y ejecución local.
