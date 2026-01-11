# Guía de Contribución - Chatbot Nutriólogo

## Estructura de Ramas

Este proyecto sigue el modelo de **Git Flow** para organizar el desarrollo:

```
main                    # Producción - Código estable
  └── development       # Integración - Código en desarrollo
       └── feature/*    # Nuevas funcionalidades
       └── bugfix/*     # Correcciones de bugs
       └── hotfix/*     # Correcciones urgentes
```

### Ramas Principales

- **main**: Código en producción, siempre estable
  - Solo se actualiza mediante Pull Requests desde `development`
  - Cada merge a main debe estar testeado y aprobado

- **development**: Rama de integración
  - Código estable pero en desarrollo
  - Aquí se integran todas las features antes de ir a main

### Ramas de Trabajo

#### Features (Nuevas Funcionalidades)
```bash
git checkout development
git pull origin development
git checkout -b feature/nombre-descriptivo
```

Ejemplos:
- `feature/rate-limit-handling`
- `feature/notificaciones-push`
- `feature/reportes-pdf`

#### Bugfixes (Correcciones)
```bash
git checkout development
git checkout -b bugfix/descripcion-del-bug
```

Ejemplos:
- `bugfix/cancelar-cita-error`
- `bugfix/validacion-telefono`

#### Hotfixes (Urgentes en Producción)
```bash
git checkout main
git checkout -b hotfix/descripcion-urgente
```

## Flujo de Trabajo Típico

### 1. Crear Nueva Feature

```bash
# 1. Asegurarte de estar en development actualizado
git checkout development
git pull origin development

# 2. Crear rama de feature
git checkout -b feature/mi-nueva-funcionalidad

# 3. Hacer cambios y commits
git add .
git commit -m "Descripción clara del cambio"

# 4. Subir a GitHub
git push origin feature/mi-nueva-funcionalidad

# 5. Crear Pull Request en GitHub
# development <- feature/mi-nueva-funcionalidad
```

### 2. Completar Feature

```bash
# 1. Mergear a development
git checkout development
git merge feature/mi-nueva-funcionalidad

# 2. Probar que todo funcione
# ... realizar pruebas ...

# 3. Subir development
git push origin development

# 4. Eliminar rama de feature (opcional)
git branch -d feature/mi-nueva-funcionalidad
```

### 3. Release a Producción

```bash
# 1. Cuando development esté estable
git checkout main
git merge development

# 2. Crear tag de versión
git tag -a v1.0.0 -m "Release v1.0.0 - Descripción"

# 3. Subir a GitHub
git push origin main --tags
```

## Convenciones de Commits

Seguimos **Conventional Commits** para mensajes claros:

### Formato
```
tipo(scope): descripción corta

Descripción detallada (opcional)

Footer (opcional)
```

### Tipos

- **feat**: Nueva funcionalidad
  ```
  feat(chatbot): agregar análisis de sentimiento
  ```

- **fix**: Corrección de bug
  ```
  fix(citas): corregir error al cancelar cita
  ```

- **docs**: Documentación
  ```
  docs(readme): actualizar instrucciones de instalación
  ```

- **style**: Formato, espacios (no afecta código)
  ```
  style(frontend): formatear código con prettier
  ```

- **refactor**: Refactorización de código
  ```
  refactor(ia_service): simplificar lógica de análisis
  ```

- **perf**: Mejoras de performance
  ```
  perf(database): agregar índice a tabla recordatorios
  ```

- **test**: Agregar tests
  ```
  test(chatbot): agregar tests unitarios para intenciones
  ```

- **chore**: Tareas de mantenimiento
  ```
  chore(deps): actualizar dependencias
  ```

### Ejemplos de Buenos Commits

```bash
# Feature
git commit -m "feat(costos): agregar dashboard de estadísticas de WhatsApp"

# Bugfix
git commit -m "fix(webhook): corregir manejo de mensajes duplicados"

# Documentación
git commit -m "docs(api): documentar endpoints de estadísticas"

# Refactor
git commit -m "refactor(scheduler): extraer lógica de cálculo de costos"
```

## Pull Requests

### Crear un PR

1. **Título**: Claro y descriptivo
   ```
   feat: Sistema de tracking de costos WhatsApp
   ```

2. **Descripción**: Incluir:
   - Qué cambia este PR
   - Por qué es necesario
   - Cómo probarlo
   - Screenshots (si aplica)

3. **Template de PR**:
   ```markdown
   ## Descripción
   [Descripción clara de los cambios]

   ## Tipo de cambio
   - [ ] Bugfix
   - [ ] Nueva feature
   - [ ] Breaking change
   - [ ] Documentación

   ## Checklist
   - [ ] El código sigue las convenciones del proyecto
   - [ ] He realizado pruebas locales
   - [ ] He actualizado la documentación
   - [ ] No hay warnings en consola
   - [ ] He probado en diferentes navegadores (frontend)

   ## Cómo probar
   1. Paso 1
   2. Paso 2
   3. Resultado esperado
   ```

## Buenas Prácticas

### Commits

- Hacer commits pequeños y frecuentes
- Cada commit debe ser una unidad lógica de cambio
- Escribir mensajes descriptivos
- No commitear código comentado
- No commitear console.logs innecesarios

### Ramas

- Mantener ramas actualizadas con `git pull origin development`
- Eliminar ramas después de merge
- No trabajar directamente en `main` o `development`
- Nombre de ramas en minúsculas con guiones

### Código

- Seguir las convenciones de estilo del proyecto
- Agregar comentarios donde sea necesario
- No subir archivos de configuración local (.env)
- No subir node_modules o __pycache__

## Comandos Útiles

```bash
# Ver estado actual
git status

# Ver ramas
git branch -a

# Cambiar de rama
git checkout nombre-rama

# Actualizar rama actual
git pull origin nombre-rama

# Ver diferencias
git diff

# Ver historial
git log --oneline --graph --all

# Deshacer cambios no commiteados
git checkout -- archivo.py

# Volver al commit anterior (cuidado!)
git reset --hard HEAD~1

# Ver cambios de un commit
git show hash-del-commit
```

## Estructura Actual del Proyecto

```
chatbot_nutriologo/
├── main                          # Producción (estable)
├── development                   # Desarrollo (integración)
└── feature/rate-limit-handling   # Feature actual (pruebas)
```

## Para Este Proyecto Específico

### Estado Actual (10 Enero 2026)

Estamos en: `feature/rate-limit-handling`

**Objetivo**: Mejorar el manejo de rate limits de OpenAI y Twilio

**Próximos pasos**:
1. Implementar sistema de reintentos
2. Agregar análisis básico sin IA como fallback
3. Mejorar logging de errores de rate limit
4. Actualizar documentación

**Cuando termines**:
```bash
# Mergear a development
git checkout development
git merge feature/rate-limit-handling

# Probar
# ...

# Mergear a main (cuando esté listo para producción)
git checkout main
git merge development
git tag -a v1.0.0 -m "Release inicial con sistema completo"
```

## Recursos

- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Semantic Versioning](https://semver.org/)
