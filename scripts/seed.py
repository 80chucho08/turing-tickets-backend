"""Carga datos de ejemplo para desarrollo y demo.

Uso (desde la raíz del repo, con el venv activo):
    python -m scripts.seed

Es idempotente: se puede correr varias veces sin duplicar datos.
Las contraseñas de aquí son SOLO para desarrollo local.
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Category, Comment, Ticket, TicketPriority, TicketStatus, User, UserRole

P = TicketPriority
S = TicketStatus

USERS = [
    # (nombre, email, contraseña, rol)
    ("Ana Torres", "admin@example.com", "Admin123!", UserRole.ADMIN),
    ("Luis Ramírez", "soporte@example.com", "Soporte123!", UserRole.ADMIN),
    ("María López", "maria@example.com", "Usuario123!", UserRole.USER),
    ("Carlos Méndez", "carlos@example.com", "Usuario123!", UserRole.USER),
    ("Sofía Herrera", "sofia@example.com", "Usuario123!", UserRole.USER),
]

CATEGORIES = [
    ("Hardware", "Equipos de cómputo, impresoras y periféricos."),
    ("Software", "Instalación, licencias y errores de aplicaciones."),
    ("Redes", "Internet, Wi-Fi, VPN y conectividad."),
    ("Accesos", "Cuentas, contraseñas y permisos."),
    ("Correo", "Buzones, listas de distribución y spam."),
]

# (título, descripción, categoría, prioridad, estado, autor, asignado, hace_horas)
TICKETS = [
    ("La VPN se desconecta cada 10 minutos", "Desde ayer la VPN se cae constantemente y pierdo el trabajo en el ERP.", "Redes", P.CRITICAL, S.IN_PROGRESS, "maria@example.com", "soporte@example.com", 2),
    ("No puedo iniciar sesión en el ERP", "Me aparece 'usuario bloqueado' aunque escribo bien la contraseña.", "Accesos", P.HIGH, S.OPEN, "carlos@example.com", None, 3),
    ("Impresora del piso 2 atasca hojas", "La impresora HP del piso 2 atasca papel en cada impresión doble cara.", "Hardware", P.MEDIUM, S.OPEN, "sofia@example.com", None, 5),
    ("Outlook no sincroniza el calendario", "Las reuniones nuevas no aparecen en el celular, solo en la computadora.", "Correo", P.MEDIUM, S.IN_PROGRESS, "maria@example.com", "admin@example.com", 8),
    ("Solicitud de licencia de Figma", "Necesito una licencia de Figma para el proyecto del nuevo portal.", "Software", P.LOW, S.OPEN, "sofia@example.com", None, 12),
    ("Wi-Fi lento en sala de juntas", "En la sala de juntas grande el Wi-Fi no pasa de 2 Mbps.", "Redes", P.HIGH, S.OPEN, "carlos@example.com", None, 20),
    ("Laptop no enciende después de actualizar", "Tras la actualización de Windows la laptop se queda en pantalla negra.", "Hardware", P.CRITICAL, S.RESOLVED, "maria@example.com", "soporte@example.com", 26),
    ("Alta de cuenta para nuevo practicante", "Ingresa un practicante el lunes; requiere correo y acceso al drive.", "Accesos", P.MEDIUM, S.RESOLVED, "carlos@example.com", "admin@example.com", 30),
    ("Recibo demasiado spam", "En la última semana me llegan más de 50 correos de spam al día.", "Correo", P.LOW, S.CLOSED, "sofia@example.com", "soporte@example.com", 48),
    ("Excel se cierra al abrir macros", "Excel se cierra sin aviso cada vez que abro el reporte con macros.", "Software", P.HIGH, S.IN_PROGRESS, "sofia@example.com", "admin@example.com", 52),
    ("Monitor parpadea", "El monitor secundario parpadea cada pocos segundos.", "Hardware", P.LOW, S.OPEN, "carlos@example.com", None, 60),
    ("Cambio de contraseña del correo", "Olvidé la contraseña del correo y el enlace de recuperación no llega.", "Accesos", P.HIGH, S.CLOSED, "maria@example.com", "admin@example.com", 72),
    ("No hay internet en el almacén", "El almacén se quedó sin internet; no podemos registrar entradas.", "Redes", P.CRITICAL, S.RESOLVED, "carlos@example.com", "soporte@example.com", 80),
    ("Instalar Python en mi equipo", "Necesito Python 3.13 y VS Code para automatizar reportes.", "Software", P.LOW, S.OPEN, "maria@example.com", None, 96),
    ("Lista de distribución de ventas", "Crear la lista ventas@ con los 8 integrantes del área comercial.", "Correo", P.MEDIUM, S.OPEN, "sofia@example.com", None, 110),
    ("Teclado con teclas pegadas", "Varias teclas del teclado se quedan pegadas; solicito reemplazo.", "Hardware", P.LOW, S.CLOSED, "carlos@example.com", "soporte@example.com", 130),
]

# (título del ticket, email del autor, texto)
COMMENTS = [
    ("La VPN se desconecta cada 10 minutos", "soporte@example.com", "Revisando los logs del concentrador VPN."),
    ("La VPN se desconecta cada 10 minutos", "maria@example.com", "Gracias, me pasa sobre todo en la tarde."),
    ("Outlook no sincroniza el calendario", "admin@example.com", "¿Qué versión de Outlook tienes en el celular?"),
    ("Laptop no enciende después de actualizar", "soporte@example.com", "Se revirtió la actualización y ya enciende."),
    ("Excel se cierra al abrir macros", "admin@example.com", "Parece un complemento dañado; lo desactivo remotamente."),
    ("No hay internet en el almacén", "soporte@example.com", "Se reemplazó el switch del almacén. Servicio restablecido."),
]


def seed_users(db: Session) -> dict[str, User]:
    users = {}
    for name, email, password, role in USERS:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(name=name, email=email, password_hash=hash_password(password), role=role)
            db.add(user)
        users[email] = user
    db.flush()  # asigna los ids sin cerrar la transacción
    return users


def seed_categories(db: Session) -> dict[str, Category]:
    categories = {}
    for name, description in CATEGORIES:
        category = db.scalar(select(Category).where(Category.name == name))
        if category is None:
            category = Category(name=name, description=description)
            db.add(category)
        categories[name] = category
    db.flush()
    return categories


def seed_tickets(db: Session, users: dict[str, User], categories: dict[str, Category]) -> int:
    # Solo si aún no hay tickets, para no duplicarlos en cada corrida.
    if db.scalar(select(func.count(Ticket.id))):
        return 0

    now = datetime.now(timezone.utc)
    tickets = {}
    for title, description, category, priority, status, author, assignee, hours_ago in TICKETS:
        created = now - timedelta(hours=hours_ago)
        ticket = Ticket(
            title=title,
            description=description,
            category_id=categories[category].id,
            priority=priority,
            status=status,
            created_by=users[author].id,
            assigned_to=users[assignee].id if assignee else None,
            created_at=created,
            updated_at=created,
        )
        db.add(ticket)
        tickets[title] = ticket
    db.flush()

    for title, author, body in COMMENTS:
        ticket = tickets[title]
        db.add(Comment(ticket_id=ticket.id, user_id=users[author].id, body=body))
    return len(tickets)


def main() -> None:
    with SessionLocal() as db:
        users = seed_users(db)
        categories = seed_categories(db)
        created = seed_tickets(db, users, categories)
        db.commit()

    print(f"Usuarios: {len(users)} · Categorías: {len(categories)} · Tickets nuevos: {created}")
    print("Admin demo: admin@example.com / Admin123!  ·  User demo: maria@example.com / Usuario123!")


if __name__ == "__main__":
    main()
