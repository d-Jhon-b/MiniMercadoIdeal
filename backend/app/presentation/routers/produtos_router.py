from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.controllers.dashboard_controller import DashboardController
from app.controllers.produto_controller import ProdutoController
from app.domain.entities.usuario import UsuarioEntity
from app.infrastructure.realtime.connection_manager import realtime_manager
from app.presentation.dependencies import (
    get_current_user,
    get_dashboard_controller,
    get_produto_controller,
)
from app.presentation.schemas.auth_schemas import MessageResponse
from app.presentation.schemas.dashboard_schemas import DashboardStatsResponse
from app.presentation.schemas.produto_schemas import (
    CheckoutBatchRequest,
    CheckoutItemRequest,
    CheckoutResponse,
    EmailCollectResponse,
    PdfImportItemResponse,
    ProdutoCreateRequest,
    ProdutoResponse,
    ProdutoUpdateRequest,
)

router = APIRouter(prefix="/produtos", tags=["Produtos e Estoque"])


async def _broadcast_dashboard_update(dashboard_controller: DashboardController) -> None:
    stats = dashboard_controller.get_stats()
    payload = DashboardStatsResponse.from_result(stats).model_dump(mode="json")
    await realtime_manager.broadcast_json(
        "dashboard",
        {"type": "DASHBOARD_STATS_UPDATE", "data": payload},
    )


@router.get("", response_model=list[ProdutoResponse], summary="Listar todos os produtos")
def list_produtos(
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
) -> list[ProdutoResponse]:
    return [ProdutoResponse.from_entity(p) for p in controller.list_all()]


@router.get("/buscar", response_model=list[ProdutoResponse], summary="Buscar produtos por nome")
def search_produtos(
    nome: str = Query(min_length=1, max_length=255),
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
) -> list[ProdutoResponse]:
    return [ProdutoResponse.from_entity(p) for p in controller.search(nome=nome)]


@router.post(
    "",
    response_model=ProdutoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar produto e estoque inicial",
)
async def create_produto(
    payload: ProdutoCreateRequest,
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> ProdutoResponse:
    created = controller.create(
        nome=payload.nome,
        categoria=payload.categoria,
        preco=payload.preco,
        quantidade=payload.quantidade,
        quantidade_minima=payload.quantidade_minima,
        validade=payload.validade,
        descricao=payload.descricao,
        numero_nf=payload.numero_nf,
        fornecedor=payload.fornecedor,
    )
    await _broadcast_dashboard_update(dashboard_controller)
    return ProdutoResponse.from_entity(created)


@router.put("/{produto_id}", response_model=ProdutoResponse, summary="Atualizar produto e estoque")
async def update_produto(
    produto_id: int,
    payload: ProdutoUpdateRequest,
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> ProdutoResponse:
    updated = controller.update(
        produto_id=produto_id,
        nome=payload.nome,
        categoria=payload.categoria,
        preco=payload.preco,
        quantidade=payload.quantidade,
        quantidade_minima=payload.quantidade_minima,
        validade=payload.validade,
        descricao=payload.descricao,
        numero_nf=payload.numero_nf,
        fornecedor=payload.fornecedor,
    )
    await _broadcast_dashboard_update(dashboard_controller)
    return ProdutoResponse.from_entity(updated)


@router.delete("/{produto_id}", response_model=MessageResponse, summary="Excluir produto")
async def delete_produto(
    produto_id: int,
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> MessageResponse:
    controller.delete(produto_id=produto_id)
    await _broadcast_dashboard_update(dashboard_controller)
    return MessageResponse(mensagem=f"Produto com ID {produto_id} excluído com sucesso.")


@router.post("/saida", response_model=ProdutoResponse, summary="Registrar saída de estoque")
async def registrar_saida(
    payload: CheckoutItemRequest,
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> ProdutoResponse:
    produto, _mov = controller.checkout_item(
        produto_id=payload.produto_id, quantidade=payload.quantidade
    )
    await _broadcast_dashboard_update(dashboard_controller)
    return ProdutoResponse.from_entity(produto)


@router.post("/checkout", response_model=CheckoutResponse, summary="Finalizar checkout de carrinho")
async def finalizar_checkout(
    payload: CheckoutBatchRequest,
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> CheckoutResponse:
    atualizados: list[ProdutoResponse] = []
    for item in payload.itens:
        produto, _mov = controller.checkout_item(
            produto_id=item.produto_id, quantidade=item.quantidade
        )
        atualizados.append(ProdutoResponse.from_entity(produto))

    await _broadcast_dashboard_update(dashboard_controller)
    return CheckoutResponse(
        mensagem="Checkout finalizado com sucesso.",
        itens_processados=len(atualizados),
        produtos_atualizados=atualizados,
    )


@router.post(
    "/importar-pdf",
    response_model=PdfImportItemResponse,
    summary="Importar nota fiscal PDF diretamente (em memória)",
)
async def importar_pdf(
    arquivo: UploadFile = File(...),
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> PdfImportItemResponse:
    content = await arquivo.read()
    result = controller.import_pdf(filename=arquivo.filename or "nota.pdf", content=content)
    if result.cadastrado:
        await _broadcast_dashboard_update(dashboard_controller)
    return PdfImportItemResponse.from_result(result)


@router.post(
    "/coletar-emails",
    response_model=EmailCollectResponse,
    summary="Coletar anexos PDF via IMAP (opcional e sanitizado)",
)
async def coletar_emails(
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: ProdutoController = Depends(get_produto_controller),
    dashboard_controller: DashboardController = Depends(get_dashboard_controller),
) -> EmailCollectResponse:
    results = controller.collect_emails()
    cadastrados = sum(1 for item in results if item.cadastrado)
    if cadastrados > 0:
        await _broadcast_dashboard_update(dashboard_controller)
    return EmailCollectResponse(
        total_processados=len(results),
        cadastrados=cadastrados,
        itens=[PdfImportItemResponse.from_result(r) for r in results],
    )
