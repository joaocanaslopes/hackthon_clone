import httpx
import pytest
import respx

from eucanutri_app.config import Config
from eucanutri_app.sync.cliente import ClienteSupabase, Sessao, SemRede, SessaoExpirada

URL = "https://x.supabase.co"
SESSAO = Sessao("tok", "ref", "u1", "Ana", 0)


def _cliente():
    return ClienteSupabase(Config(URL, "pk"))


@respx.mock
def test_entrar_devolve_sessao_com_nome():
    respx.post(f"{URL}/auth/v1/token").mock(return_value=httpx.Response(200, json={
        "access_token": "a", "refresh_token": "r", "expires_at": 99,
        "user": {"id": "u1", "email": "ana@raiz.pt", "user_metadata": {"full_name": "Ana Silva"}},
    }))
    sessao = _cliente().entrar("ana@raiz.pt", "segredo")
    assert sessao == Sessao("a", "r", "u1", "Ana Silva", 99)


@respx.mock
def test_entrar_sem_nome_usa_email():
    respx.post(f"{URL}/auth/v1/token").mock(return_value=httpx.Response(200, json={
        "access_token": "a", "refresh_token": "r", "expires_at": 99,
        "user": {"id": "u1", "email": "ana@raiz.pt", "user_metadata": {}},
    }))
    assert _cliente().entrar("ana@raiz.pt", "s").nome == "ana@raiz.pt"


@respx.mock
def test_selecionar_pagina_e_envia_accept_profile():
    paginas = [[{"i": i} for i in range(1000)], [{"i": i} for i in range(1000)], [{"i": i} for i in range(3)]]
    pedidos = []

    def responder(request):
        pedidos.append(request)
        return httpx.Response(200, json=paginas[len(pedidos) - 1])

    respx.get(f"{URL}/rest/v1/parcelas_talhoes").mock(side_effect=responder)
    linhas = _cliente().selecionar("parcelas_talhoes", SESSAO)
    assert len(linhas) == 2003
    assert pedidos[0].headers["Accept-Profile"] == "eucanutri"
    assert pedidos[0].headers["Authorization"] == "Bearer tok"
    assert pedidos[1].headers["Range"] == "1000-1999"


@respx.mock
def test_inserir_usa_merge_duplicates_e_content_profile():
    rota = respx.post(f"{URL}/rest/v1/visitas_verif_carencia").mock(return_value=httpx.Response(201))
    _cliente().inserir_ou_atualizar("visitas_verif_carencia", [{"id_visita_verif_carencia": "v"}], SESSAO, "id_visita_verif_carencia")
    pedido = rota.calls.last.request
    assert "resolution=merge-duplicates" in pedido.headers["Prefer"]
    assert pedido.headers["Content-Profile"] == "eucanutri"
    assert pedido.url.params["on_conflict"] == "id_visita_verif_carencia"


@respx.mock
def test_401_vira_sessao_expirada():
    respx.get(f"{URL}/rest/v1/parcelas_talhoes").mock(return_value=httpx.Response(401, json={}))
    with pytest.raises(SessaoExpirada):
        _cliente().selecionar("parcelas_talhoes", SESSAO)


@respx.mock
def test_erro_de_ligacao_vira_sem_rede():
    respx.get(f"{URL}/rest/v1/parcelas_talhoes").mock(side_effect=httpx.ConnectError("x"))
    with pytest.raises(SemRede):
        _cliente().selecionar("parcelas_talhoes", SESSAO)


@respx.mock
def test_enviar_ficheiro_usa_upsert():
    rota = respx.post(f"{URL}/storage/v1/object/fotos/visitas/u1/f.jpg").mock(return_value=httpx.Response(200))
    _cliente().enviar_ficheiro("fotos", "visitas/u1/f.jpg", b"123", "image/jpeg", SESSAO)
    assert rota.calls.last.request.headers["x-upsert"] == "true"


@respx.mock
def test_rpc_usa_esquema_public():
    rota = respx.post(f"{URL}/rest/v1/rpc/contexto_parcela").mock(return_value=httpx.Response(200, json=[{"codigo": "CE01"}]))
    assert _cliente().rpc("contexto_parcela", {"id_parcela": "p"}, SESSAO) == [{"codigo": "CE01"}]
    assert rota.calls.last.request.headers["Content-Profile"] == "public"
