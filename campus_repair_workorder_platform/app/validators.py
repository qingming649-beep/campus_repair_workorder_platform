import re
from marshmallow import Schema, fields, validates, ValidationError, validate
from app.models import WorkOrder, User

class PhoneValidator:
    @staticmethod
    def validate(phone):
        if not phone:
            raise ValidationError('手机号不能为空')
        if not re.match(r'^1[3-9]\d{9}$', phone):
            raise ValidationError('手机号格式不正确')
        return True

class RepairTypeValidator:
    @staticmethod
    def validate(repair_type):
        if repair_type not in WorkOrder.REPAIR_TYPES:
            raise ValidationError(f'报修类型必须是以下之一: {", ".join(WorkOrder.REPAIR_TYPES)}')
        return True

class StatusValidator:
    @staticmethod
    def validate(status):
        if status not in WorkOrder.STATUS_TYPES:
            raise ValidationError(f'状态必须是以下之一: {", ".join(WorkOrder.STATUS_TYPES)}')
        return True
    
    @staticmethod
    def validate_transition(from_status, to_status):
        transitions = {
            'pending': ['accepted', 'cancelled'],
            'accepted': ['processing', 'cancelled'],
            'processing': ['completed'],
            'completed': [],
            'cancelled': []
        }
        
        if to_status not in transitions.get(from_status, []):
            raise ValidationError(f'无法从 {from_status} 状态流转到 {to_status} 状态')
        return True

class RoleValidator:
    @staticmethod
    def validate(role):
        valid_roles = ['student', 'maintenance', 'admin']
        if role not in valid_roles:
            raise ValidationError(f'角色必须是以下之一: {", ".join(valid_roles)}')
        return True

class UserLoginSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=1, max=64))
    password = fields.Str(required=True, validate=validate.Length(min=1))

class UserRegisterSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=3, max=64))
    password = fields.Str(required=True, validate=validate.Length(min=6))
    name = fields.Str(required=True, validate=validate.Length(min=1, max=64))
    phone = fields.Str(required=True)
    role = fields.Str(missing='student')
    
    @validates('phone')
    def validate_phone(self, value):
        PhoneValidator.validate(value)
    
    @validates('role')
    def validate_role(self, value):
        RoleValidator.validate(value)

class WorkOrderCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=128))
    description = fields.Str(required=True, validate=validate.Length(min=1))
    repair_type = fields.Str(required=True)
    location = fields.Str(required=True, validate=validate.Length(min=1, max=128))
    contact_phone = fields.Str(required=True)
    
    @validates('repair_type')
    def validate_repair_type(self, value):
        RepairTypeValidator.validate(value)
    
    @validates('contact_phone')
    def validate_contact_phone(self, value):
        PhoneValidator.validate(value)

class WorkOrderUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=128))
    description = fields.Str(validate=validate.Length(min=1))
    location = fields.Str(validate=validate.Length(min=1, max=128))
    contact_phone = fields.Str()
    
    @validates('contact_phone')
    def validate_contact_phone(self, value):
        if value:
            PhoneValidator.validate(value)

class StatusUpdateSchema(Schema):
    status = fields.Str(required=True)
    remark = fields.Str()
    
    @validates('status')
    def validate_status(self, value):
        StatusValidator.validate(value)
