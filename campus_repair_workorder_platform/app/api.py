from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User, WorkOrder, StatusLog
from app.validators import (
    UserLoginSchema, UserRegisterSchema, WorkOrderCreateSchema, 
    WorkOrderUpdateSchema, StatusUpdateSchema, StatusValidator
)
from marshmallow import ValidationError

api_bp = Blueprint('api', __name__)

@api_bp.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供 JSON 数据'}), 400
    
    try:
        validated_data = UserRegisterSchema().load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    if User.query.filter_by(username=validated_data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    user = User(
        username=validated_data['username'],
        name=validated_data['name'],
        phone=validated_data['phone'],
        role=validated_data.get('role', 'student')
    )
    user.set_password(validated_data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201

@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供 JSON 数据'}), 400
    
    try:
        validated_data = UserLoginSchema().load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    user = User.query.filter_by(username=validated_data['username']).first()
    
    if not user or not user.check_password(validated_data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@api_bp.route('/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    return jsonify({
        'user': user.to_dict()
    }), 200

@api_bp.route('/workorders', methods=['POST'])
@jwt_required()
def create_workorder():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供 JSON 数据'}), 400
    
    try:
        validated_data = WorkOrderCreateSchema().load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    work_order = WorkOrder(
        title=validated_data['title'],
        description=validated_data['description'],
        repair_type=validated_data['repair_type'],
        location=validated_data['location'],
        contact_phone=validated_data['contact_phone'],
        submitter_id=user_id
    )
    
    db.session.add(work_order)
    db.session.flush()
    
    status_log = StatusLog(
        work_order_id=work_order.id,
        from_status=None,
        to_status='pending',
        operator_id=user_id,
        remark='工单创建'
    )
    
    db.session.add(status_log)
    db.session.commit()
    
    return jsonify({
        'message': '工单创建成功',
        'work_order': work_order.to_dict()
    }), 201

@api_bp.route('/workorders', methods=['GET'])
@jwt_required()
def get_workorders():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    status = request.args.get('status')
    repair_type = request.args.get('repair_type')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = WorkOrder.query
    
    if user.role == 'student':
        query = query.filter_by(submitter_id=user_id)
    elif user.role == 'maintenance':
        query = query.filter(
            (WorkOrder.assignee_id == user_id) | (WorkOrder.status == 'pending')
        )
    
    if status:
        query = query.filter_by(status=status)
    
    if repair_type:
        query = query.filter_by(repair_type=repair_type)
    
    query = query.order_by(WorkOrder.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    work_orders = [wo.to_dict() for wo in pagination.items]
    
    return jsonify({
        'work_orders': work_orders,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200

@api_bp.route('/workorders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_workorder(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    work_order = WorkOrder.query.get_or_404(order_id)
    
    if user.role == 'student' and work_order.submitter_id != user_id:
        return jsonify({'error': '无权访问此工单'}), 403
    
    status_logs = [log.to_dict() for log in work_order.status_logs]
    
    return jsonify({
        'work_order': work_order.to_dict(),
        'status_logs': status_logs
    }), 200

@api_bp.route('/workorders/<int:order_id>', methods=['PUT'])
@jwt_required()
def update_workorder(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    work_order = WorkOrder.query.get_or_404(order_id)
    
    if user.role == 'student' and work_order.submitter_id != user_id:
        return jsonify({'error': '无权修改此工单'}), 403
    
    if work_order.status != 'pending':
        return jsonify({'error': '只能修改待处理状态的工单'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供 JSON 数据'}), 400
    
    try:
        validated_data = WorkOrderUpdateSchema().load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    for key, value in validated_data.items():
        setattr(work_order, key, value)
    
    db.session.commit()
    
    return jsonify({
        'message': '工单更新成功',
        'work_order': work_order.to_dict()
    }), 200

@api_bp.route('/workorders/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_workorder_status(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    work_order = WorkOrder.query.get_or_404(order_id)
    
    if user.role == 'student':
        return jsonify({'error': '学生无权修改工单状态'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '请提供 JSON 数据'}), 400
    
    try:
        validated_data = StatusUpdateSchema().load(data)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    new_status = validated_data['status']
    remark = validated_data.get('remark', '')
    
    try:
        StatusValidator.validate_transition(work_order.status, new_status)
    except ValidationError as err:
        return jsonify({'error': err.messages}), 400
    
    old_status = work_order.status
    work_order.status = new_status
    
    if new_status == 'accepted':
        work_order.assignee_id = user_id
    
    if new_status == 'completed':
        work_order.completed_at = datetime.utcnow()
    
    status_log = StatusLog(
        work_order_id=work_order.id,
        from_status=old_status,
        to_status=new_status,
        operator_id=user_id,
        remark=remark
    )
    
    db.session.add(status_log)
    db.session.commit()
    
    return jsonify({
        'message': '工单状态更新成功',
        'work_order': work_order.to_dict()
    }), 200

@api_bp.route('/workorders/<int:order_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_workorder(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    work_order = WorkOrder.query.get_or_404(order_id)
    
    if user.role == 'student' and work_order.submitter_id != user_id:
        return jsonify({'error': '无权取消此工单'}), 403
    
    if work_order.status not in ['pending', 'accepted']:
        return jsonify({'error': '只能取消待处理或已接受的工单'}), 400
    
    old_status = work_order.status
    work_order.status = 'cancelled'
    
    status_log = StatusLog(
        work_order_id=work_order.id,
        from_status=old_status,
        to_status='cancelled',
        operator_id=user_id,
        remark='工单取消'
    )
    
    db.session.add(status_log)
    db.session.commit()
    
    return jsonify({
        'message': '工单已取消',
        'work_order': work_order.to_dict()
    }), 200

@api_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_statistics():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    if user.role != 'admin':
        return jsonify({'error': '只有管理员可以查看统计数据'}), 403
    
    total_orders = WorkOrder.query.count()
    
    status_stats = {}
    for status in WorkOrder.STATUS_TYPES:
        count = WorkOrder.query.filter_by(status=status).count()
        status_stats[status] = count
    
    type_stats = {}
    for repair_type in WorkOrder.REPAIR_TYPES:
        count = WorkOrder.query.filter_by(repair_type=repair_type).count()
        type_stats[repair_type] = count
    
    maintenance_users = User.query.filter_by(role='maintenance').all()
    maintenance_stats = []
    for mu in maintenance_users:
        assigned_count = WorkOrder.query.filter_by(assignee_id=mu.id).count()
        completed_count = WorkOrder.query.filter_by(
            assignee_id=mu.id, status='completed'
        ).count()
        maintenance_stats.append({
            'user_id': mu.id,
            'name': mu.name,
            'phone': mu.phone,
            'assigned_count': assigned_count,
            'completed_count': completed_count
        })
    
    return jsonify({
        'total_orders': total_orders,
        'status_stats': status_stats,
        'type_stats': type_stats,
        'maintenance_stats': maintenance_stats
    }), 200

@api_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    if user.role != 'admin':
        return jsonify({'error': '只有管理员可以查看用户列表'}), 403
    
    role = request.args.get('role')
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    
    users = [u.to_dict() for u in query.all()]
    
    return jsonify({
        'users': users
    }), 200
