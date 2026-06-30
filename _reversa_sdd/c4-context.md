# C4 Contexto — erp-ufg

```mermaid
C4Context
    title Diagrama de Contexto do ERP UFG
    
    Person(admin, "Administrador / Técnico", "Gerencia o ciclo de vida de clientes, incidentes e mudanças.")
    
    System_Boundary(c1, "ERP UFG") {
        System(erp_system, "ERP System", "Provê interface web e lógica de negócio para gestão empresarial e ITMS.")
    }
    
    Rel(admin, erp_system, "Acessa via navegador", "HTTPS")
```
