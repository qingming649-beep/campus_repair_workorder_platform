from app import create_app, db
from app.models import User, WorkOrder, StatusLog
from datetime import datetime

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'WorkOrder': WorkOrder, 'StatusLog': StatusLog}

@app.cli.command()
def init_db():
    db.create_all()
    print('数据库初始化完成')

@app.cli.command()
def seed_data():
    if User.query.count() > 0:
        print('数据库已有数据，跳过填充')
        return
    
    admin = User(
        username='admin',
        name='管理员',
        phone='13800138000',
        role='admin'
    )
    admin.set_password('admin123')
    
    maintenance1 = User(
        username='maintenance1',
        name='维修员张三',
        phone='13800138001',
        role='maintenance'
    )
    maintenance1.set_password('123456')
    
    maintenance2 = User(
        username='maintenance2',
        name='维修员李四',
        phone='13800138002',
        role='maintenance'
    )
    maintenance2.set_password('123456')
    
    student1 = User(
        username='student1',
        name='学生王五',
        phone='13800138003',
        role='student'
    )
    student1.set_password('123456')
    
    student2 = User(
        username='student2',
        name='学生赵六',
        phone='13800138004',
        role='student'
    )
    student2.set_password('123456')
    
    db.session.add_all([admin, maintenance1, maintenance2, student1, student2])
    db.session.flush()
    
    order1 = WorkOrder(
        title='宿舍水龙头漏水',
        description='3号楼302宿舍卫生间水龙头漏水，需要维修',
        repair_type='dormitory',
        location='3号楼302宿舍',
        contact_phone='13800138003',
        submitter_id=student1.id,
        status='pending'
    )
    
    order2 = WorkOrder(
        title='教室投影仪无法使用',
        description='教学楼A栋201教室投影仪无法开机，影响上课',
        repair_type='classroom',
        location='教学楼A栋201教室',
        contact_phone='13800138004',
        submitter_id=student2.id,
        status='accepted',
        assignee_id=maintenance1.id
    )
    
    order3 = WorkOrder(
        title='网络无法连接',
        description='图书馆2楼无线网络无法连接，已经持续2天',
        repair_type='network',
        location='图书馆2楼',
        contact_phone='13800138003',
        submitter_id=student1.id,
        status='completed',
        assignee_id=maintenance2.id,
        completed_at=datetime.utcnow()
    )
    
    order4 = WorkOrder(
        title='路灯不亮',
        description='操场北侧路灯有3盏不亮，晚上活动不安全',
        repair_type='utilities',
        location='操场北侧',
        contact_phone='13800138004',
        submitter_id=student2.id,
        status='processing',
        assignee_id=maintenance1.id
    )
    
    db.session.add_all([order1, order2, order3, order4])
    db.session.flush()
    
    log1 = StatusLog(
        work_order_id=order1.id,
        from_status=None,
        to_status='pending',
        operator_id=student1.id,
        remark='工单创建'
    )
    
    log2 = StatusLog(
        work_order_id=order2.id,
        from_status=None,
        to_status='pending',
        operator_id=student2.id,
        remark='工单创建'
    )
    
    log3 = StatusLog(
        work_order_id=order2.id,
        from_status='pending',
        to_status='accepted',
        operator_id=maintenance1.id,
        remark='维修员已接单'
    )
    
    log4 = StatusLog(
        work_order_id=order3.id,
        from_status=None,
        to_status='pending',
        operator_id=student1.id,
        remark='工单创建'
    )
    
    log5 = StatusLog(
        work_order_id=order3.id,
        from_status='pending',
        to_status='accepted',
        operator_id=maintenance2.id,
        remark='维修员已接单'
    )
    
    log6 = StatusLog(
        work_order_id=order3.id,
        from_status='accepted',
        to_status='processing',
        operator_id=maintenance2.id,
        remark='开始维修'
    )
    
    log7 = StatusLog(
        work_order_id=order3.id,
        from_status='processing',
        to_status='completed',
        operator_id=maintenance2.id,
        remark='维修完成，网络已恢复'
    )
    
    log8 = StatusLog(
        work_order_id=order4.id,
        from_status=None,
        to_status='pending',
        operator_id=student2.id,
        remark='工单创建'
    )
    
    log9 = StatusLog(
        work_order_id=order4.id,
        from_status='pending',
        to_status='accepted',
        operator_id=maintenance1.id,
        remark='维修员已接单'
    )
    
    log10 = StatusLog(
        work_order_id=order4.id,
        from_status='accepted',
        to_status='processing',
        operator_id=maintenance1.id,
        remark='开始检查路灯故障'
    )
    
    db.session.add_all([log1, log2, log3, log4, log5, log6, log7, log8, log9, log10])
    db.session.commit()
    
    print('示例数据填充完成')
    print('')
    print('测试账号：')
    print('  管理员: admin / admin123')
    print('  维修员1: maintenance1 / 123456')
    print('  维修员2: maintenance2 / 123456')
    print('  学生1: student1 / 123456')
    print('  学生2: student2 / 123456')

def init_database():
    with app.app_context():
        db.create_all()
        
        if User.query.count() == 0:
            admin = User(
                username='admin',
                name='管理员',
                phone='13800138000',
                role='admin'
            )
            admin.set_password('admin123')
            
            maintenance1 = User(
                username='maintenance1',
                name='维修员张三',
                phone='13800138001',
                role='maintenance'
            )
            maintenance1.set_password('123456')
            
            maintenance2 = User(
                username='maintenance2',
                name='维修员李四',
                phone='13800138002',
                role='maintenance'
            )
            maintenance2.set_password('123456')
            
            student1 = User(
                username='student1',
                name='学生王五',
                phone='13800138003',
                role='student'
            )
            student1.set_password('123456')
            
            student2 = User(
                username='student2',
                name='学生赵六',
                phone='13800138004',
                role='student'
            )
            student2.set_password('123456')
            
            db.session.add_all([admin, maintenance1, maintenance2, student1, student2])
            db.session.flush()
            
            order1 = WorkOrder(
                title='宿舍水龙头漏水',
                description='3号楼302宿舍卫生间水龙头漏水，需要维修',
                repair_type='dormitory',
                location='3号楼302宿舍',
                contact_phone='13800138003',
                submitter_id=student1.id,
                status='pending'
            )
            
            order2 = WorkOrder(
                title='教室投影仪无法使用',
                description='教学楼A栋201教室投影仪无法开机，影响上课',
                repair_type='classroom',
                location='教学楼A栋201教室',
                contact_phone='13800138004',
                submitter_id=student2.id,
                status='accepted',
                assignee_id=maintenance1.id
            )
            
            order3 = WorkOrder(
                title='网络无法连接',
                description='图书馆2楼无线网络无法连接，已经持续2天',
                repair_type='network',
                location='图书馆2楼',
                contact_phone='13800138003',
                submitter_id=student1.id,
                status='completed',
                assignee_id=maintenance2.id,
                completed_at=datetime.utcnow()
            )
            
            order4 = WorkOrder(
                title='路灯不亮',
                description='操场北侧路灯有3盏不亮，晚上活动不安全',
                repair_type='utilities',
                location='操场北侧',
                contact_phone='13800138004',
                submitter_id=student2.id,
                status='processing',
                assignee_id=maintenance1.id
            )
            
            db.session.add_all([order1, order2, order3, order4])
            db.session.flush()
            
            log1 = StatusLog(
                work_order_id=order1.id,
                from_status=None,
                to_status='pending',
                operator_id=student1.id,
                remark='工单创建'
            )
            
            log2 = StatusLog(
                work_order_id=order2.id,
                from_status=None,
                to_status='pending',
                operator_id=student2.id,
                remark='工单创建'
            )
            
            log3 = StatusLog(
                work_order_id=order2.id,
                from_status='pending',
                to_status='accepted',
                operator_id=maintenance1.id,
                remark='维修员已接单'
            )
            
            log4 = StatusLog(
                work_order_id=order3.id,
                from_status=None,
                to_status='pending',
                operator_id=student1.id,
                remark='工单创建'
            )
            
            log5 = StatusLog(
                work_order_id=order3.id,
                from_status='pending',
                to_status='accepted',
                operator_id=maintenance2.id,
                remark='维修员已接单'
            )
            
            log6 = StatusLog(
                work_order_id=order3.id,
                from_status='accepted',
                to_status='processing',
                operator_id=maintenance2.id,
                remark='开始维修'
            )
            
            log7 = StatusLog(
                work_order_id=order3.id,
                from_status='processing',
                to_status='completed',
                operator_id=maintenance2.id,
                remark='维修完成，网络已恢复'
            )
            
            log8 = StatusLog(
                work_order_id=order4.id,
                from_status=None,
                to_status='pending',
                operator_id=student2.id,
                remark='工单创建'
            )
            
            log9 = StatusLog(
                work_order_id=order4.id,
                from_status='pending',
                to_status='accepted',
                operator_id=maintenance1.id,
                remark='维修员已接单'
            )
            
            log10 = StatusLog(
                work_order_id=order4.id,
                from_status='accepted',
                to_status='processing',
                operator_id=maintenance1.id,
                remark='开始检查路灯故障'
            )
            
            db.session.add_all([log1, log2, log3, log4, log5, log6, log7, log8, log9, log10])
            db.session.commit()
            
            print('数据库初始化完成，示例数据已填充')
            print('')
            print('测试账号：')
            print('  管理员: admin / admin123')
            print('  维修员1: maintenance1 / 123456')
            print('  维修员2: maintenance2 / 123456')
            print('  学生1: student1 / 123456')
            print('  学生2: student2 / 123456')
        else:
            print('数据库已存在，跳过初始化')

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
