from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    OPERADOR = "operador"


class CategoriaEstoque(StrEnum):
    ALIMENTOS = "Alimentos"
    BEBIDAS = "Bebidas"
    LATICINIOS = "Laticínios"


class TipoMovimentacao(StrEnum):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    AJUSTE = "AJUSTE"


class TipoAtividade(StrEnum):
    ADICAO = "Adição"
    ATUALIZACAO = "Atualização"
    SAIDA = "Saída"
    ALERTA = "Alerta"
    EXCLUSAO = "Exclusão"


class TipoNotificacao(StrEnum):
    BAIXO_ESTOQUE = "baixo-estoque"
    VALIDADE = "validade"
