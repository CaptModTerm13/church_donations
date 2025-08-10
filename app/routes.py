from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, abort
from sqlalchemy import func
from .extensions import db
from .models import Donation
from .forms import DonationForm
from datetime import datetime, date

main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

@main_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('PAGINATION_PAGE_SIZE', 10)
    donations = Donation.query.order_by(Donation.date_of_payment.desc()).paginate(page=page, per_page=per_page, error_out=False)
    form = DonationForm()
    return render_template('index.html', donations=donations, form=form)

@main_bp.route('/donation/new', methods=['POST'])
def create_donation():
    form = DonationForm()
    if form.validate_on_submit():
        donation = Donation(
            date_of_payment=form.date_of_payment.data,
            payee_name=form.payee_name.data.strip(),
            address=form.address.data.strip() if form.address.data else None,
            offered_amount=form.offered_amount.data or 0,
            installment1=form.installment1.data or 0,
            installment2=form.installment2.data or 0,
            installment4=form.installment4.data or 0,
        )
        donation.recalc_total()
        db.session.add(donation)
        db.session.commit()
        flash('Donation saved', 'success')
    else:
        flash('Validation failed: ' + '; '.join([f"{field}: {','.join(errors)}" for field, errors in form.errors.items()]), 'danger')
    return redirect(url_for('main.index'))

@main_bp.route('/reports')
def reports():
    total_received = db.session.query(func.sum(Donation.total_amount)).scalar() or 0
    total_offered = db.session.query(func.sum(Donation.offered_amount)).scalar() or 0
    date_filter = request.args.get('date')
    per_person_name = request.args.get('name')

    day_total = None
    if date_filter:
        try:
            d = datetime.strptime(date_filter, '%Y-%m-%d').date()
            day_total = db.session.query(func.sum(Donation.total_amount)).filter(Donation.date_of_payment == d).scalar() or 0
        except ValueError:
            flash('Invalid date format. Use YYYY-MM-DD', 'warning')

    per_person_total = None
    person_donations = []
    if per_person_name:
        person_donations = Donation.query.filter(Donation.payee_name.ilike(f"%{per_person_name}%")).all()
        per_person_total = sum(d.total_amount for d in person_donations)

    return render_template('reports.html', total_received=total_received, total_offered=total_offered,
                           day_total=day_total, day=date_filter, per_person_total=per_person_total,
                           per_person_name=per_person_name, person_donations=person_donations)

# API endpoints

@api_bp.route('/donations', methods=['GET'])
def api_list_donations():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config.get('PAGINATION_PAGE_SIZE', 10), type=int)
    pagination = Donation.query.order_by(Donation.date_of_payment.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        'items': [d.to_dict() for d in pagination.items],
        'total': pagination.total,
        'page': pagination.page,
        'pages': pagination.pages
    })

@api_bp.route('/donations/<int:donation_id>', methods=['GET'])
def api_get_donation(donation_id):
    donation = db.session.get(Donation, donation_id)
    if not donation:
        abort(404)
    return jsonify(donation.to_dict())

@api_bp.route('/donations', methods=['POST'])
def api_create_donation():
    data = request.get_json(force=True, silent=True) or {}
    required = ['date_of_payment', 'payee_name', 'offered_amount']
    missing = [r for r in required if not data.get(r)]
    if missing:
        return jsonify({'error': f'Missing required fields: {", ".join(missing)}'}), 400
    try:
        d = datetime.strptime(data['date_of_payment'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'date_of_payment must be YYYY-MM-DD'}), 400
    payee_name = data['payee_name'].strip()
    if not payee_name:
        return jsonify({'error': 'payee_name cannot be empty'}), 400
    numeric_fields = {}
    for f in ['offered_amount', 'installment1', 'installment2', 'installment4']:
        try:
            val = float(data.get(f, 0) or 0)
            if val < 0:
                return jsonify({'error': f'{f} cannot be negative'}), 400
            numeric_fields[f] = val
        except (TypeError, ValueError):
            return jsonify({'error': f'{f} must be numeric'}), 400
    donation = Donation(
        date_of_payment=d,
        payee_name=payee_name,
        address=data.get('address'),
        **numeric_fields,
    )
    donation.recalc_total()
    try:
        db.session.add(donation)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Database error creating donation'}), 500
    return jsonify(donation.to_dict()), 201

@api_bp.route('/donations/<int:donation_id>', methods=['PUT', 'PATCH'])
def api_update_donation(donation_id):
    donation = db.session.get(Donation, donation_id)
    if not donation:
        abort(404)
    data = request.get_json(force=True, silent=True) or {}
    if 'date_of_payment' in data:
        try:
            donation.date_of_payment = datetime.strptime(data['date_of_payment'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'date_of_payment must be YYYY-MM-DD'}), 400
    for field in ['payee_name', 'address']:
        if field in data:
            val = data[field].strip() if isinstance(data[field], str) else data[field]
            if field == 'payee_name' and not val:
                return jsonify({'error': 'payee_name cannot be empty'}), 400
            setattr(donation, field, val)
    for num_field in ['offered_amount', 'installment1', 'installment2', 'installment4']:
        if num_field in data:
            try:
                val = float(data[num_field] or 0)
                if val < 0:
                    return jsonify({'error': f'{num_field} cannot be negative'}), 400
                setattr(donation, num_field, val)
            except (TypeError, ValueError):
                return jsonify({'error': f'{num_field} must be numeric'}), 400
    donation.recalc_total()
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Database error updating donation'}), 500
    return jsonify(donation.to_dict())

@api_bp.route('/donations/<int:donation_id>', methods=['DELETE'])
def api_delete_donation(donation_id):
    donation = db.session.get(Donation, donation_id)
    if not donation:
        abort(404)
    try:
        db.session.delete(donation)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Database error deleting donation'}), 500
    return jsonify({'status': 'deleted'})

@api_bp.route('/reports/summary', methods=['GET'])
def api_reports_summary():
    total_received = db.session.query(func.sum(Donation.total_amount)).scalar() or 0
    total_offered = db.session.query(func.sum(Donation.offered_amount)).scalar() or 0
    return jsonify({'total_received': total_received, 'total_offered': total_offered})

@api_bp.route('/reports/day/<string:day>', methods=['GET'])
def api_reports_day(day):
    try:
        d = datetime.strptime(day, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400
    day_total = db.session.query(func.sum(Donation.total_amount)).filter(Donation.date_of_payment == d).scalar() or 0
    return jsonify({'date': day, 'total_received': day_total})

@api_bp.route('/reports/person')
def api_reports_person():
    name = request.args.get('name')
    if not name:
        return jsonify({'error': 'name query param required'}), 400
    donations = Donation.query.filter(Donation.payee_name.ilike(f"%{name}%")).all()
    return jsonify({'name': name, 'total_received': sum(d.total_amount for d in donations), 'items': [d.to_dict() for d in donations]})

@api_bp.route('/health', methods=['GET'])
def api_health():
    # Basic health check: attempt lightweight DB query
    try:
        db.session.execute(db.select(1))
        return jsonify({'status': 'ok'}), 200
    except Exception:
        return jsonify({'status': 'error'}), 500
