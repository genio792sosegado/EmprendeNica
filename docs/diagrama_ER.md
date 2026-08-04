# Diagrama ER — EmprendeNica

```mermaid
erDiagram
    USERS ||--o{ PRODUCTS : publica
    USERS ||--o{ AUDIT_LOGS : genera

    USERS {
        INTEGER id PK
        TEXT name
        TEXT username UK
        TEXT password
        TEXT role
    }

    PRODUCTS {
        INTEGER id PK
        TEXT name
        TEXT description
        REAL price
        INTEGER stock
        INTEGER user_id FK
    }

    AUDIT_LOGS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT action
        TEXT created_at
    }
```

## Normalización (2FN)

La base usa claves primarias simples (`id`) en las tres tablas. Por ello no existen dependencias parciales respecto de una clave compuesta. Además, los atributos de cada tabla dependen de su propia clave primaria y los datos de usuario se mantienen separados de los productos y de la auditoría.

**Relaciones:**
- Un usuario puede publicar muchos productos.
- Un usuario puede generar muchos registros de auditoría.
- Cada producto pertenece a un usuario.
- Cada registro de auditoría puede estar asociado a un usuario.
