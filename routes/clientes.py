from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from models import db, Cliente, Venda, ItemVenda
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
        if not nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return render_template('clientes/novo.html')

        cliente = Cliente(
            nome=nome,
            cnpj=request.form.get('cnpj', '').strip(),
            telefone=request.form.get('telefone', '').strip(),
            email=request.form.get('email', '').strip(),
            rua=request.form.get('rua', '').strip(),
            numero=request.form.get('numero', '').strip(),
            bairro=request.form.get('bairro', '').strip(),
            cidade=request.form.get('cidade', '').strip(),
            estado=request.form.get('estado', '').strip().upper(),
            cep=request.form.get('cep', '').strip(),
            usuario_id=current_user.id,
        )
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
        if not nome:
            flash('O nome do cliente é obrigatório.', 'erro')
            return render_template('clientes/editar.html', cliente=cliente)

        cliente.nome = nome
        cliente.cnpj = request.form.get('cnpj', '').strip()
        cliente.telefone = request.form.get('telefone', '').strip()
        cliente.email = request.form.get('email', '').strip()
        cliente.rua = request.form.get('rua', '').strip()
        cliente.numero = request.form.get('numero', '').strip()
        cliente.bairro = request.form.get('bairro', '').strip()
        cliente.cidade = request.form.get('cidade', '').strip()
        cliente.estado = request.form.get('estado', '').strip().upper()
        cliente.cep = request.form.get('cep', '').strip()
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


@clientes_bp.route('/clientes/<int:cliente_id>/venda', methods=['POST'])
@login_required
def nova_venda(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    if cliente.usuario_id != current_user.id:
        abort(403)

    data_str = request.form.get('data', '').strip()
    produtos = request.form.getlist('produto[]')
    quantidades = request.form.getlist('quantidade[]')
    precos = request.form.getlist('preco[]')

    if not any(p.strip() for p in produtos):
        flash('Adicione pelo menos um item à venda.', 'erro')
        return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))

    if data_str:
        try:
            data = datetime.strptime(data_str, '%Y-%m-%d')
        except ValueError:
            flash('Data inválida.', 'erro')
            return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))
    else:
        data = datetime.utcnow()

    venda = Venda(cliente_id=cliente_id, data=data)
    db.session.add(venda)
    db.session.flush()

    for produto, qtd_str, preco_str in zip(produtos, quantidades, precos):
        produto = produto.strip()
        if not produto:
            continue
        try:
            quantidade = int(qtd_str)
            preco = float(preco_str)
        except ValueError:
            flash('Quantidade e preço devem ser números válidos.', 'erro')
            db.session.rollback()
            return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))

        if quantidade <= 0 or preco <= 0:
            flash('Quantidade e preço devem ser maiores que zero.', 'erro')
            db.session.rollback()
            return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))

        item = ItemVenda(produto=produto, quantidade=quantidade, preco=preco, venda_id=venda.id)
        db.session.add(item)

    db.session.commit()
    flash('Venda registrada com sucesso!', 'sucesso')
    return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))


@clientes_bp.route('/venda/<int:venda_id>/excluir', methods=['POST'])
@login_required
def excluir_venda(venda_id):
    venda = Venda.query.get_or_404(venda_id)
    if venda.cliente.usuario_id != current_user.id:
        abort(403)

    cliente_id = venda.cliente_id
    db.session.delete(venda)
    db.session.commit()

    flash('Venda excluída.', 'sucesso')
    return redirect(url_for('clientes.detalhes', cliente_id=cliente_id))


@clientes_bp.route('/vendas')
@login_required
def todas_vendas():
    clientes_ids = [c.id for c in Cliente.query.filter_by(usuario_id=current_user.id).all()]
    vendas = (Venda.query
              .filter(Venda.cliente_id.in_(clientes_ids))
              .order_by(Venda.data.desc())
              .all())
    return render_template('vendas/lista.html', vendas=vendas)
