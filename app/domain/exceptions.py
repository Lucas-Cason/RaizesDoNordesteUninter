class DomainException(Exception):
    error_code = "ERRO_DOMINIO"
    http_status = 400

    def __init__(self, message: str, details: list | None = None):
        self.message = message
        self.details = details or []
        super().__init__(message)


class RecursoNaoEncontrado(DomainException):
    error_code = "RECURSO_NAO_ENCONTRADO"
    http_status = 404


class CredenciaisInvalidas(DomainException):
    error_code = "CREDENCIAIS_INVALIDAS"
    http_status = 401


class AcessoNaoAutorizado(DomainException):
    error_code = "ACESSO_NAO_AUTORIZADO"
    http_status = 401


class PermissaoNegada(DomainException):
    error_code = "PERMISSAO_NEGADA"
    http_status = 403


class EstoqueInsuficiente(DomainException):
    error_code = "ESTOQUE_INSUFICIENTE"
    http_status = 409


class ConflitoDeEstado(DomainException):
    error_code = "CONFLITO_DE_ESTADO"
    http_status = 409


class ConsentimentoLGPDObrigatorio(DomainException):
    error_code = "CONSENTIMENTO_LGPD_OBRIGATORIO"
    http_status = 422


class RequisicaoInvalida(DomainException):
    error_code = "REQUISICAO_INVALIDA"
    http_status = 422
