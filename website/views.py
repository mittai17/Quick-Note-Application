from flask import Blueprint, render_template, request, flash, jsonify
from flask_login import login_required, current_user
from .models import Note
from . import db
import json

views = Blueprint('views', __name__)

@views.route('/', methods=['GET'])
@login_required
def home():
    return render_template("home.html", user=current_user)

@views.route('/api/notes', methods=['GET'])
@login_required
def get_notes():
    notes = Note.query.filter_by(user_id=current_user.id).all()
    return jsonify([{'id': n.id, 'data': n.data, 'date': n.date} for n in notes])

@views.route('/api/notes', methods=['POST'])
@login_required
def add_note():
    # The CSRF token is checked by Flask-WTF if CSRFProtect is enabled globally,
    # but for JSON requests, we might need to handle it or ensure we send it.
    note_data = request.json.get('note')
    if note_data:
        new_note = Note(data=note_data, user_id=current_user.id)
        db.session.add(new_note)
        db.session.commit()
        return jsonify({'success': True, 'note': {'id': new_note.id, 'data': new_note.data, 'date': new_note.date}})
    return jsonify({'success': False, 'error': 'Note is too short!'}), 400

@views.route('/api/notes/<int:note_id>', methods=['DELETE'])
@login_required
def delete_note(note_id):
    note = Note.query.get(note_id)
    if note:
        if note.user_id == current_user.id:
            db.session.delete(note)
            db.session.commit()
            return jsonify({'success': True})
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    return jsonify({'success': False, 'error': 'Not found'}), 404

@views.route('/api/notes/<int:note_id>', methods=['PUT'])
@login_required
def edit_note(note_id):
    note = Note.query.get(note_id)
    if note:
        if note.user_id == current_user.id:
            note_data = request.json.get('note')
            if note_data:
                note.data = note_data
                db.session.commit()
                return jsonify({'success': True, 'note': {'id': note.id, 'data': note.data, 'date': note.date}})
            return jsonify({'success': False, 'error': 'Empty note data'}), 400
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    return jsonify({'success': False, 'error': 'Not found'}), 404
