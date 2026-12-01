"""Autorización en servidor y persistencia por organización.

SQLite se admite exclusivamente para pruebas locales. El despliegue usa Postgres.
No se interpreta un rol, organización ni plan aportado por un token del cliente.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import uuid

ROLES = ('Administrador', 'Analista', 'Revisor', 'Lector')
PERMISSIONS = {
    'Administrador': {'read', 'create', 'invite', 'review'},
    'Analista': {'read', 'create'},
    'Revisor': {'read', 'review'},
    'Lector': {'read'},
}


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, dsn, *, local_test=False):
        self.dsn = dsn
        self.sqlite = local_test
        if not local_test and not dsn.startswith(('postgresql://', 'postgres://')):
            raise ValueError('Se requiere PostgreSQL externo')

    @contextmanager
    def connection(self):
        if self.sqlite:
            import sqlite3
            conn = sqlite3.connect(self.dsn)
            conn.row_factory = sqlite3.Row
        else:
            import psycopg
            from psycopg.rows import dict_row
            conn = psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=8)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def query(self, conn, sql, args=()):
        return conn.execute(sql.replace('?', '%s') if not self.sqlite else sql, args)

    def initialize(self):
        statements = [
            'CREATE TABLE IF NOT EXISTS ar_orgs (id TEXT PRIMARY KEY, name TEXT NOT NULL, owner TEXT NOT NULL, plan TEXT NOT NULL, created TEXT NOT NULL)',
            'CREATE TABLE IF NOT EXISTS ar_members (org TEXT NOT NULL, subject TEXT NOT NULL, role TEXT NOT NULL, PRIMARY KEY(org,subject))',
            'CREATE TABLE IF NOT EXISTS ar_invites (org TEXT NOT NULL, email TEXT NOT NULL, role TEXT NOT NULL, PRIMARY KEY(org,email))',
            'CREATE TABLE IF NOT EXISTS ar_projects (id TEXT PRIMARY KEY, org TEXT NOT NULL, title TEXT NOT NULL, creator TEXT NOT NULL, created TEXT NOT NULL)',
            'CREATE TABLE IF NOT EXISTS ar_reports (id TEXT PRIMARY KEY, org TEXT NOT NULL, project TEXT NOT NULL, payload TEXT NOT NULL, digest TEXT NOT NULL, creator TEXT NOT NULL, created TEXT NOT NULL)',
            'CREATE TABLE IF NOT EXISTS ar_reviews (id TEXT PRIMARY KEY, org TEXT NOT NULL, report TEXT NOT NULL, digest TEXT NOT NULL, reviewer TEXT NOT NULL, verdict TEXT NOT NULL, reason TEXT NOT NULL, created TEXT NOT NULL)',
            'CREATE TABLE IF NOT EXISTS ar_events (id TEXT PRIMARY KEY, org TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, target TEXT NOT NULL, created TEXT NOT NULL)',
        ]
        with self.connection() as c:
            for sql in statements:
                self.query(c, sql)

    def _require(self, c, subject, org, permission):
        row = self.query(c, 'SELECT role FROM ar_members WHERE org=? AND subject=?', (org, subject)).fetchone()
        if not row or permission not in PERMISSIONS.get(row['role'], set()):
            raise PermissionError('Acceso denegado para esta empresa y operación')
        return row['role']

    def _event(self, c, org, subject, action, target):
        self.query(c, 'INSERT INTO ar_events VALUES (?,?,?,?,?,?)', (uuid.uuid4().hex, org, subject, action, target, now()))

    def organizations(self, subject):
        with self.connection() as c:
            return [dict(r) for r in self.query(c, 'SELECT o.*,m.role FROM ar_orgs o JOIN ar_members m ON o.id=m.org WHERE m.subject=? ORDER BY o.created', (subject,)).fetchall()]

    def create_organization(self, subject, name):
        name = name.strip()
        if not subject or not 2 <= len(name) <= 100:
            raise ValueError('Nombre de empresa entre 2 y 100 caracteres')
        with self.connection() as c:
            if self.query(c, 'SELECT id FROM ar_orgs WHERE owner=?', (subject,)).fetchone():
                raise ValueError('El piloto permite una empresa propia por cuenta')
            org = uuid.uuid4().hex
            self.query(c, 'INSERT INTO ar_orgs VALUES (?,?,?,?,?)', (org, name, subject, 'Piloto', now()))
            self.query(c, 'INSERT INTO ar_members VALUES (?,?,?)', (org, subject, 'Administrador'))
            self._event(c, org, subject, 'organization_created', org)
            return org

    def invite(self, subject, org, email, role):
        email = email.strip().lower()
        if role not in ROLES or '@' not in email or len(email) > 254:
            raise ValueError('Correo o rol inválido')
        with self.connection() as c:
            self._require(c, subject, org, 'invite')
            self.query(c, 'INSERT INTO ar_invites VALUES (?,?,?) ON CONFLICT(org,email) DO UPDATE SET role=excluded.role', (org, email, role))
            self._event(c, org, subject, 'invitation_registered', email)

    def claim_invitations(self, subject, email, verified):
        # verified debe provenir exclusivamente de st.user / proveedor OIDC.
        if verified is not True or not email:
            return
        with self.connection() as c:
            invitations = self.query(c, 'SELECT org,role FROM ar_invites WHERE email=?', (email.lower(),)).fetchall()
            for invite in invitations:
                self.query(c, 'INSERT INTO ar_members VALUES (?,?,?) ON CONFLICT(org,subject) DO NOTHING', (invite['org'], subject, invite['role']))
                self.query(c, 'DELETE FROM ar_invites WHERE org=? AND email=?', (invite['org'], email.lower()))
                self._event(c, invite['org'], subject, 'invitation_claimed', subject)

    def projects(self, subject, org):
        with self.connection() as c:
            self._require(c, subject, org, 'read')
            return [dict(r) for r in self.query(c, 'SELECT * FROM ar_projects WHERE org=? ORDER BY created', (org,)).fetchall()]

    def create_project(self, subject, org, title):
        title = title.strip()
        if not 2 <= len(title) <= 120:
            raise ValueError('Título entre 2 y 120 caracteres')
        with self.connection() as c:
            self._require(c, subject, org, 'create')
            # Serializa cambios por empresa para aplicar el límite concurrente.
            self.query(c, 'UPDATE ar_orgs SET plan=plan WHERE id=?', (org,))
            count = self.query(c, 'SELECT COUNT(*) AS n FROM ar_projects WHERE org=?', (org,)).fetchone()['n']
            if count >= 3:
                raise ValueError('Piloto: máximo tres proyectos por empresa')
            project = uuid.uuid4().hex
            self.query(c, 'INSERT INTO ar_projects VALUES (?,?,?,?,?)', (project, org, title, subject, now()))
            self._event(c, org, subject, 'project_created', project)
            return project

    def save_report(self, subject, org, project, payload):
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)
        if len(raw.encode()) > 2_000_000:
            raise ValueError('Evidencia: máximo 2 MB')
        with self.connection() as c:
            self._require(c, subject, org, 'create')
            if not self.query(c, 'SELECT id FROM ar_projects WHERE id=? AND org=?', (project, org)).fetchone():
                raise PermissionError('Proyecto no disponible')
            self.query(c, 'UPDATE ar_orgs SET plan=plan WHERE id=?', (org,))
            if self.query(c, 'SELECT COUNT(*) AS n FROM ar_reports WHERE org=?', (org,)).fetchone()['n'] >= 30:
                raise ValueError('Piloto: máximo 30 versiones de evidencia')
            rid = uuid.uuid4().hex
            digest = hashlib.sha256(raw.encode()).hexdigest()
            self.query(c, 'INSERT INTO ar_reports VALUES (?,?,?,?,?,?,?)', (rid, org, project, raw, digest, subject, now()))
            self._event(c, org, subject, 'report_saved', rid)
            return rid

    def reports(self, subject, org, project):
        with self.connection() as c:
            self._require(c, subject, org, 'read')
            return [dict(r) for r in self.query(c, 'SELECT * FROM ar_reports WHERE org=? AND project=? ORDER BY created DESC', (org, project)).fetchall()]

    def review(self, subject, org, rid, verdict, reason):
        if verdict not in ('Aprobado', 'Requiere cambios') or not 10 <= len(reason.strip()) <= 4000:
            raise ValueError('Indique decisión y justificación de 10 a 4000 caracteres')
        with self.connection() as c:
            self._require(c, subject, org, 'review')
            report = self.query(c, 'SELECT digest,creator FROM ar_reports WHERE id=? AND org=?', (rid, org)).fetchone()
            if not report:
                raise PermissionError('Reporte no disponible')
            if report['creator'] == subject:
                raise PermissionError('La revisión requiere una persona distinta del autor')
            self.query(c, 'INSERT INTO ar_reviews VALUES (?,?,?,?,?,?,?,?)', (uuid.uuid4().hex, org, rid, report['digest'], subject, verdict, reason.strip(), now()))
            self._event(c, org, subject, 'review_recorded', rid)

    def reviews(self, subject, org, rid):
        with self.connection() as c:
            self._require(c, subject, org, 'read')
            return [dict(r) for r in self.query(c, 'SELECT * FROM ar_reviews WHERE org=? AND report=? ORDER BY created', (org, rid)).fetchall()]
