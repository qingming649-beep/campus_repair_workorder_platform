from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(64), nullable=False)
    phone = db.Column(db.String(11), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    orders_submitted = db.relationship('WorkOrder', foreign_keys='WorkOrder.submitter_id', 
                                      backref='submitter', lazy='dynamic')
    orders_assigned = db.relationship('WorkOrder', foreign_keys='WorkOrder.assignee_id', 
                                     backref='assignee', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'name': self.name,
            'phone': self.phone,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class WorkOrder(db.Model):
    REPAIR_TYPES = ['dormitory', 'classroom', 'network', 'utilities']
    STATUS_TYPES = ['pending', 'accepted', 'processing', 'completed', 'cancelled']
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, nullable=False)
    repair_type = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(128), nullable=False)
    contact_phone = db.Column(db.String(11), nullable=False)
    
    status = db.Column(db.String(20), nullable=False, default='pending')
    
    submitter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    status_logs = db.relationship('StatusLog', backref='work_order', lazy='dynamic', 
                                  order_by='StatusLog.created_at')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'repair_type': self.repair_type,
            'location': self.location,
            'contact_phone': self.contact_phone,
            'status': self.status,
            'submitter_id': self.submitter_id,
            'submitter_name': self.submitter.name if self.submitter else None,
            'assignee_id': self.assignee_id,
            'assignee_name': self.assignee.name if self.assignee else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class StatusLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_order.id'), nullable=False)
    from_status = db.Column(db.String(20), nullable=True)
    to_status = db.Column(db.String(20), nullable=False)
    operator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    remark = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'work_order_id': self.work_order_id,
            'from_status': self.from_status,
            'to_status': self.to_status,
            'operator_id': self.operator_id,
            'remark': self.remark,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
