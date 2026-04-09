from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from models import db, Cliente, Anotacao
from datetime import datetime

clientes_bp = Blueprint('clientes', __name__)


@clientes_bp.route('/')
@login_required
def lista():
    clientes = Cliente.query.filter_by(usuario_id=current_user.id).order_by(Cliente.nome).all()
    return render_template('clientes/lista.html', clientes=clientes)


@clientes_bp.route('/clientes/novo', methods=['GET', 'POST'])
@login_required
def novo():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()

        if not nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return render_template('clientes/novo.html')

        cliente = Cliente(nome=nome, telefone=telefone, usuario_id=current_user.id)
        db.session.add(cliente)
        db.session.commit()

        flash(f'Cliente "{nome}" adicionado com sucesso!', 'sucesso')
        return redirect(url_for('clientes.lista'))

    return render_template('clientes/novo.html')


@clientes_bp.route('/clientes/<int:cliente_id>')
@login_required
def detalhes(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.usuario_id != current_user.id:
        abort(403)
    today = datetime.utcnow().strftime('%Y-%m-%d')
    return render_template('clientes/detalhes.html', cliente=cliente, today=today)


@clientes_bp.route('/clientes/<int:cliente_id>/editar', methods=['GET', 'POST'])
@login_required
def editar(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.usuario_id != current_user.id:
        abort(403)

    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()

        if not nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return render_template('clientes/editar.html', cliente=cliente)

        cliente.nome = nome
        cliente.telefone = telefone
        db.session.commit()

        flash('Cliente atualizado com sucesso!', 'sucesso')
        return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))

    return render_template('clientes/editar.html', cliente=cliente)


@clientes_bp.route('/clientes/<int:cliente_id>/excluir', methods=['POST'])
@login_required
def excluir(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.usuario_id != current_user.id:
        abort(403)

    db.session.delete(cliente)
    db.session.commit()

    flash(f'Cliente "{cliente.nome}" excluído.', 'sucesso')
    return redirect(url_for('clientes.lista'))


@clientes_bp.route('/clientes/<int:cliente_id>/anotacao', methods=['POST'])
@login_required
def nova_anotacao(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.usuario_id != current_user.id:
        abort(403)

    texto = request.form.get('texto', '').strip()
    data_str = request.form.get('data', '').strip()

    if not texto:
        flash('A anotação não pode estar vazia.', 'erro')
        return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))

    if data_str:
        try:
            data = datetime.strptime(data_str, '%Y-%m-%d')
        except ValueError:
            flash('Data inválida.', 'erro')
            return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))
    else:
        data = datetime.utcnow()

    anotacao = Anotacao(texto=texto, cliente_id=cliente_id, data=data)
    db.session.add(anotacao)
    db.session.commit()

    flash('Anotação adicionada.', 'sucesso')
    return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))


@clientes_bp.route('/anotacao/<int:anotacao_id>/excluir', methods=['POST'])
@login_required
def excluir_anotacao(anotacao_id):
    anotacao = Anotacao.query.get_or_404(anotacao_id)
    if anotacao.cliente.usuario_id != current_user.id:
        abort(403)

    cliente_id = anotacao.cliente_id
    db.session.delete(anotacao)
    db.session.commit()

    flash('Anotação excluída.', 'sucesso')
    return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))
