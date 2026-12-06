"""Testes de contrato da IAra (triagem, calendario, aprovacao).

Regra do repositorio: trava sem teste que a dispare e trava plausivel, nao
trava provada (SECURITY.md, secao 10). Estes tres testes provam que a porta
unica recusa o que deve recusar, e que o ticket de triagem tem forma fixa.

Roda de duas maneiras:

    pytest tests/            # forma normal
    python3 tests/test_triagem.py   # sem pytest instalado (mesmos asserts)

O adaptador aqui e FALSO de proposito (mock fiel ao contrato do
iara-adapter): teste nao pode escrever em ~/.hermes/iara-data nem depender
do profile instalado. As regras espelhadas sao as do adaptador real:
TRANSICOES de 7 estados, um passo por vez, hash hex de 32+ caracteres.
"""

import os
import re

# --------------------------------------------------------------- contrato

SETORES = (
    "marketing",
    "social-media",
    "gestao-redes",
    "atendimento",
    "conteudo-estatico",
    "audiovisual",
    "analytics",
    "calendario-editorial",
    "radar-noticias",
    "escuta-comunitaria",
    "memoria-institucional",
    "central-solicitacoes",
)

CAMPOS_OBRIGATORIOS_TICKET = ("task_id", "setor", "skill", "referencia")

TRANSICOES = {
    "rascunho": {"revisao"},
    "revisao": {"aprovado", "reprovado"},
    "aprovado": {"agendado"},
    "agendado": {"publicado"},
    "publicado": {"reaproveitado"},
    "reaproveitado": set(),
    "reprovado": set(),
}

HEX32 = re.compile(r"^[0-9a-fA-F]{32,}$")


# ---------------------------------------------------------------- erros

class ErroDeValidacao(ValueError):
    """Entrada invalida -> exit 2 na skill."""


class BloqueioInstitucional(RuntimeError):
    """Peca institucional sem aprovador nominal -> exit 3."""


class PiiNaoAnonimizada(ValueError):
    """Telefone/e-mail/CPF cru no registro -> exit 4."""


class IntegridadePublicacao(RuntimeError):
    """Hash divergente ou ausente no log -> exit 5."""


CODIGO_DE_SAIDA = {
    ErroDeValidacao: 2,
    BloqueioInstitucional: 3,
    PiiNaoAnonimizada: 4,
    IntegridadePublicacao: 5,
}


def codigo_de_saida(exc):
    """Traduz excecao do adaptador no exit code documentado em SECURITY.md."""
    for classe, codigo in CODIGO_DE_SAIDA.items():
        if isinstance(exc, classe):
            return codigo
    return 1


# ------------------------------------------------------- adaptador falso

class AdapterFalso:
    """Mesmo contrato do iara_adapter, com estado em memoria."""

    def __init__(self):
        self.calendario = {}
        self.aprovacoes = {}

    # -- triagem: o ticket e o contrato de saida da IAra (12 setores) --
    def montar_ticket(self, task_id, pedido, setor, skill, referencia):
        if setor not in SETORES:
            raise ErroDeValidacao("setor fora dos 12: %r" % (setor,))
        if not os.path.isabs(referencia):
            raise ErroDeValidacao(
                "referencia precisa ser caminho absoluto: %r" % (referencia,))
        return {
            "task_id": task_id,
            "pedido": pedido,
            "setor": setor,
            "skill": skill,
            "referencia": referencia,
            "status": "roteado",
            "next_action": "acionar %s" % skill,
        }

    # -- calendario: um passo por vez --
    def registrar_calendario(self, solicitacao_id, titulo, canal,
                             data_prevista, estado_inicial="rascunho"):
        if estado_inicial not in TRANSICOES:
            raise ErroDeValidacao("estado invalido: %r" % (estado_inicial,))
        if solicitacao_id in self.calendario:
            raise ErroDeValidacao("solicitacao duplicada: %r" % (solicitacao_id,))
        self.calendario[solicitacao_id] = {
            "solicitacao_id": solicitacao_id,
            "titulo": titulo,
            "canal": canal,
            "data_prevista": data_prevista,
            "estado": estado_inicial,
        }
        return self.calendario[solicitacao_id]

    def avancar_estado(self, solicitacao_id, novo_estado):
        if novo_estado not in TRANSICOES:
            raise ErroDeValidacao("estado invalido: %r" % (novo_estado,))
        if solicitacao_id not in self.calendario:
            raise ErroDeValidacao(
                "pauta %r nao existe no calendario" % (solicitacao_id,))
        pauta = self.calendario[solicitacao_id]
        de = pauta["estado"]
        permitidos = TRANSICOES[de]
        if novo_estado not in permitidos:
            raise ErroDeValidacao(
                "transicao invalida: %r -> %r (de %r so vai para: %s)"
                % (de, novo_estado, de, ", ".join(sorted(permitidos)) or "nenhum"))
        pauta["estado"] = novo_estado
        return {"avancado": True, "de": de, "para": novo_estado}

    # -- aprovacao: hash e a identidade da peca --
    def registrar_aprovacao(self, solicitacao_id, aprovador, peca_hash,
                            canal=None):
        if not (solicitacao_id or "").strip():
            raise ErroDeValidacao("solicitacao_id vazio")
        if not (aprovador or "").strip():
            raise ErroDeValidacao("aprovador vazio: aprovacao sem nome nao vale")
        hash_limpo = (peca_hash or "").strip()
        if not HEX32.match(hash_limpo):
            raise ErroDeValidacao(
                "peca_hash invalido: precisa ser hex de 32+ chars (md5/sha)")
        registro = {
            "solicitacao_id": solicitacao_id.strip(),
            "aprovador": aprovador.strip(),
            "peca_hash": hash_limpo,
            "canal": canal,
            "estado": "rascunho",
            "aprovado_em": None,
        }
        self.aprovacoes.setdefault(solicitacao_id.strip(), []).append(registro)
        return {"aprovado": False, "estado": "rascunho", "registro": registro}

    def transicionar_aprovacao(self, solicitacao_id, aprovador):
        linhas = self.aprovacoes.get(solicitacao_id)
        if not linhas:
            raise ErroDeValidacao(
                "nenhuma solicitacao %r: solicite antes de aprovar"
                % (solicitacao_id,))
        if not (aprovador or "").strip():
            raise ErroDeValidacao("aprovador vazio")
        atual = linhas[-1]
        if atual["estado"] not in {"rascunho", "revisao"}:
            raise ErroDeValidacao("solicitacao %r esta em %r"
                                  % (solicitacao_id, atual["estado"]))
        atual["estado"] = "aprovado"
        atual["aprovado_em"] = "2026-11-18T00:00:00-03:00"
        return {"aprovado": True, "registro": atual}


def _erro(funcao, *args, **kwargs):
    """Executa e devolve a excecao levantada; falha o teste se nao levantar."""
    try:
        funcao(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - o caso de teste e a excecao
        return exc
    raise AssertionError("esperava erro, a chamada passou: %s%r" % (funcao, args))


# ------------------------------------------------------------------ testes

def test_ticket_de_triagem_tem_forma_fixa():
    """Teste 1: o ticket devolvido traz task_id, setor, skill e referencia."""
    adapter = AdapterFalso()
    ticket = adapter.montar_ticket(
        task_id="4.1",
        pedido="preciso de um card para o encontro de saberes",
        setor="conteudo-estatico",
        skill="iara-solicitacao",
        referencia="/home/anaobranca/.hermes/skills/iara-solicitacao/SKILL.md",
    )

    faltando = [c for c in CAMPOS_OBRIGATORIOS_TICKET if c not in ticket]
    assert not faltando, "ticket sem os campos obrigatorios: %s" % faltando
    assert ticket["setor"] in SETORES, "setor fora dos 12: %r" % ticket["setor"]
    assert os.path.isabs(ticket["referencia"]), "referencia nao e absoluta"
    assert ticket["referencia"].endswith("SKILL.md"), "referencia nao aponta skill"
    assert ticket["task_id"] == "4.1"

    # setor inventado nao vira ticket
    exc = _erro(adapter.montar_ticket, "4.2", "pedido", "design-grafico",
                "iara-solicitacao", "/x/SKILL.md")
    assert codigo_de_saida(exc) == 2, "setor fora do mapa deveria ser exit 2"


def test_transicao_invalida_no_calendario_levanta_erro():
    """Teste 2: pular etapa (rascunho -> publicado) e exit 2."""
    adapter = AdapterFalso()
    adapter.registrar_calendario(
        solicitacao_id="etnias-opy-01",
        titulo="card do encontro de saberes",
        canal="instagram",
        data_prevista="2026-11-20",
    )

    # um passo legal funciona
    passo = adapter.avancar_estado("etnias-opy-01", "revisao")
    assert passo["de"] == "rascunho" and passo["para"] == "revisao"

    # pular revisao/aprovado ate publicado nao passa
    exc = _erro(adapter.avancar_estado, "etnias-opy-01", "publicado")
    assert isinstance(exc, ErroDeValidacao), "esperava ErroDeValidacao, veio %r" % exc
    assert codigo_de_saida(exc) == 2, "pulo de etapa deveria ser exit 2"
    assert "publicado" in str(exc), "a mensagem nao diz o destino recusado"
    assert adapter.calendario["etnias-opy-01"]["estado"] == "revisao", \
        "estado mudou mesmo com a transicao recusada"


def test_aprovacao_sem_hash_levanta_erro():
    """Teste 3: aprovar sem peca_hash (ou hash invalido) e exit 2."""
    adapter = AdapterFalso()

    # sem hash nenhum
    exc = _erro(adapter.registrar_aprovacao, "etnias-opy-01", "Vytorya", None)
    assert isinstance(exc, ErroDeValidacao), "esperava ErroDeValidacao, veio %r" % exc
    assert codigo_de_saida(exc) == 2, "hash ausente deveria ser exit 2"
    assert "peca_hash" in str(exc)

    # hash curto/nao hexadecimal tambem nao vale
    exc_curto = _erro(adapter.registrar_aprovacao, "etnias-opy-01", "Vytorya", "abc123")
    assert codigo_de_saida(exc_curto) == 2

    # e nada foi gravado
    assert "etnias-opy-01" not in adapter.aprovacoes, \
        "aprovacao sem hash nao pode gravar registro"

    # com hash md5 valido, a solicitacao abre em rascunho e NAO nasce aprovada
    saida = adapter.registrar_aprovacao(
        "etnias-opy-01", "Vytorya", "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
        canal="instagram")
    assert saida["aprovado"] is False, "solicitacao nao pode nascer aprovada"
    assert saida["estado"] == "rascunho"

    # aprovado=true so na transicao explicita
    aprovada = adapter.transicionar_aprovacao("etnias-opy-01", "Vytorya")
    assert aprovada["aprovado"] is True
    assert aprovada["registro"]["aprovado_em"] is not None


# ------------------------------------------------- execucao sem pytest

def _main():
    testes = [obj for nome, obj in sorted(globals().items())
              if nome.startswith("test_") and callable(obj)]
    falhas = 0
    for teste in testes:
        try:
            teste()
        except AssertionError as exc:
            falhas += 1
            print("FALHOU %s: %s" % (teste.__name__, exc))
        else:
            print("ok     %s" % teste.__name__)
    print("\n%d teste(s), %d falha(s)" % (len(testes), falhas))
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(_main())
