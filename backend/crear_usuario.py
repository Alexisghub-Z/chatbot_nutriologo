"""Script para crear usuario administrador"""
from app.database import SessionLocal
from app.models import Usuario
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def crear_usuario_admin():
    db = SessionLocal()

    try:
        # Verificar si ya existe un usuario
        usuario_existente = db.query(Usuario).first()

        if usuario_existente:
            print('=' * 50)
            print('Ya existe un usuario en el sistema:')
            print(f'Email: {usuario_existente.email}')
            print(f'Nombre: {usuario_existente.nombre}')
            print('=' * 50)
        else:
            # Crear usuario por defecto
            nuevo_usuario = Usuario(
                nombre='Nutriólogo Admin',
                email='admin@nutricion.com',
                password_hash=pwd_context.hash('admin123'),
                activo=True
            )
            db.add(nuevo_usuario)
            db.commit()

            print('=' * 50)
            print('✅ Usuario creado exitosamente!')
            print('=' * 50)
            print('Email: admin@nutricion.com')
            print('Password: admin123')
            print('=' * 50)
            print('\nPuedes usar estas credenciales para iniciar sesión')

    except Exception as e:
        print(f'❌ Error al crear usuario: {e}')
        db.rollback()
    finally:
        db.close()

if __name__ == '__main__':
    crear_usuario_admin()
