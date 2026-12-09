"""Validação humana das previsões da IA. Qualquer técnico autenticado revê a fila (v_previsoes_pendentes) e regista a
decisão em validacoes_previsao, que alimenta v_exemplos_elegiveis_treino.

Dois passos explícitos: "Preparar validação" (revê o que vai ser gravado) → "Confirmar e gravar (commit)".

Segundo circuito, para visitas feitas só com o questionário (fotografias sem previsão da IA): a fila é
v_fotos_sem_previsao_pendentes e a decisão grava-se em validacoes_campo. Os exemplos elegíveis para treino vêm de
v_exemplos_elegiveis_treino_todos (origem_rotulo: previsao_ia | campo_direto)."""
import pandas as pd
import streamlit as st

from eucanutri_web import estado, previsoes
from eucanutri_web.ia.hibrido import CLASSES
from eucanutri_web.supabase_online import mensagem_erro
from eucanutri_web.ui import tema
from eucanutri_web.ui.componentes import nome_talhao, tabela_probabilidades_guardadas
from eucanutri_app.chave.campos import SECOES

PREPARADA, MENSAGEM = "validacao_preparada", "validacao_mensagem"
PREPARADA_CAMPO = "validacao_campo_preparada"
MIGRACAO_20 = "a migração 20_previsoes_validacao.sql"
EXTENSAO_CAMPO = ("a extensão SQL das validações de campo (validacoes_campo, v_fotos_sem_previsao_pendentes e "
                  "v_exemplos_elegiveis_treino_todos)")
tema.barra_pagina("Registos", "Validação de dados", "Qualquer técnico autenticado")

if MENSAGEM in st.session_state:
    st.success(st.session_state.pop(MENSAGEM))


def _ler(funcao, chave, sql=MIGRACAO_20):
    if chave not in st.session_state:
        try:
            st.session_state[chave] = estado.executar(funcao)
        except Exception as erro:
            st.session_state[chave] = None
            st.error(f"Não foi possível ler {chave.removeprefix('val_')}: {mensagem_erro(erro)}. "
                     f"Confirme que {sql} foi aplicada.")
    return st.session_state[chave] or []


def _recarregar():
    for chave in ("val_pendentes", "val_elegiveis", "val_recentes", "val_sem_previsao", "val_campo_recentes"):
        st.session_state.pop(chave, None)


def _rotulo_foto(f: dict) -> str:
    talhao = nome_talhao(f) if f.get("cod_talhao") else f.get("id_parcela") or "—"
    return (f"{talhao} · {str(f.get('dt_visita') or '—')[:10]} · {f.get('filename') or f['id_foto']}"
            f" · hipótese {f.get('hipotese_tecnico') or '—'}")


pendentes = _ler(previsoes.pendentes, "val_pendentes")
sem_previsao = _ler(previsoes.fotos_sem_previsao_pendentes, "val_sem_previsao", EXTENSAO_CAMPO)
aba_fila, aba_campo, aba_treino, aba_hist = st.tabs([
    f"Por validar ({len(pendentes)})", f"Visitas / fotos sem previsão IA ({len(sem_previsao)})",
    "Elegíveis para treino", "Últimas validações"])

with aba_fila:
    if st.button("↻ Atualizar fila", key="val_atualizar"):
        _recarregar()
        st.rerun()
    if not pendentes:
        st.info("Não há previsões por validar.")
    else:
        por_id = {p["id_previsao"]: p for p in pendentes}
        id_prev = st.selectbox(
            "Previsão", list(por_id), key="val_escolha",
            format_func=lambda i: f"{nome_talhao(por_id[i]) if por_id[i].get('cod_talhao') else por_id[i].get('id_parcela') or '—'}"
                                  f" · {str(por_id[i].get('dt_visita') or por_id[i]['criado_em'])[:10]} · "
                                  f"{por_id[i]['classe_prevista']} ({float(por_id[i]['confianca']):.0%}) · {por_id[i]['modelo']}")
        p = por_id[id_prev]
        c_img, c_info = st.columns([1, 1.3], gap="medium")
        with c_img, tema.cartao("val_img"):
            tema.titulo_cartao("Fotografia", p.get("filename") or p["id_foto"])
            chave_img = f"val_img_{p['id_foto']}"
            if p.get("photo_path") and chave_img not in st.session_state:
                try:
                    st.session_state[chave_img] = estado.executar(previsoes.descarregar_foto, p["photo_path"])
                except Exception as erro:
                    st.session_state[chave_img] = None
                    st.warning(f"Imagem indisponível: {mensagem_erro(erro)}")
            if st.session_state.get(chave_img):
                st.image(st.session_state[chave_img], width="stretch")
            st.markdown(
                f"**Talhão** {p.get('id_parcela') or '—'} · {p.get('regiao') or ''}  \n"
                f"**Visita** {str(p.get('dt_visita') or '—')[:16].replace('T', ' ')} · {p.get('responsavel_registo') or '—'}  \n"
                f"**Hipótese do técnico na visita** {p.get('hipotese_tecnico') or '—'}  \n"
                f"**Previsão feita por** {p.get('criado_por_nome') or '—'} em {str(p['criado_em'])[:16].replace('T', ' ')}")
            loc = p.get("localizacao") or {}
            if loc.get("lat") is not None:
                st.caption(f"Localização ({loc.get('origem')}): {loc['lat']:.5f}, {loc['lon']:.5f}")
        with c_info, tema.cartao("val_info"):
            tema.titulo_cartao("Previsão da IA", f"{p['classe_prevista']} ({float(p['confianca']):.1%})")
            st.caption(f"Original do modelo: {p['classe_prevista_original']} ({float(p['confianca_original']):.1%}) · "
                       f"{p['versao_modelo']} · {p['versao_regras']}")
            tabela_probabilidades_guardadas(p.get("probabilidades_originais"), p.get("probabilidades_ajustadas"))
            if p.get("regras_aplicadas"):
                st.caption("Regras aplicadas: " + " · ".join(p["regras_aplicadas"]))
            with st.expander("Respostas de contexto / filtros"):
                st.dataframe(pd.DataFrame(list((p.get("contexto") or {}).items()), columns=["Filtro", "Resposta"]),
                             hide_index=True, width="stretch")
            clima = p.get("clima") or {}
            with st.expander("Contexto climático usado"):
                obs = ((clima.get("ipma") or {}).get("observacao") or {})
                if obs:
                    st.caption(f"IPMA {obs.get('estacao')} ({obs.get('distancia_km')} km): T {obs.get('temp_min_c')}–"
                               f"{obs.get('temp_max_c')} °C, precipitação 24 h {obs.get('precipitacao_mm')} mm, "
                               f"HR {obs.get('humidade_media_pct')} %")
                resumo = ((clima.get("supabase") or {}).get("resumo") or {})
                if resumo:
                    st.caption(f"Supabase clima_* ({resumo.get('n_dias')} dias): precipitação "
                               f"{resumo.get('precipitacao_total_mm')} mm, ET {resumo.get('evapotranspiracao_total_mm')} mm, "
                               f"dias com geada {resumo.get('dias_geada_tmin_le_0')}")
                st.json(clima, expanded=False)

        with tema.cartao("val_form"):
            tema.titulo_cartao("Decisão do técnico")
            with st.form(f"form_{id_prev}"):
                decisao = st.radio("Decisão", list(previsoes.DECISOES), format_func=previsoes.DECISOES.get,
                                   horizontal=True)
                classe = st.selectbox("Classe final (confirmada ou corrigida)", CLASSES,
                                      index=CLASSES.index(p["classe_prevista"]))
                fundamento = st.text_area("Fundamento / observações", placeholder="Obrigatório numa correção")
                c1, c2 = st.columns(2)
                tecnico = c1.text_input("Técnico", value=estado.nome_tecnico())
                apta = c2.checkbox("Fotografia adequada para treino do modelo")
                preparar = st.form_submit_button("Preparar validação", width="stretch")
            if preparar:
                erros = previsoes.erros_validacao(decisao, classe, p["classe_prevista"], fundamento, apta, tecnico)
                if erros:
                    st.session_state.pop(PREPARADA, None)
                    for e in erros:
                        st.error(e)
                else:
                    st.session_state[PREPARADA] = previsoes.linha_validacao(id_prev, decisao, classe, fundamento,
                                                                            apta, tecnico)

            linha = st.session_state.get(PREPARADA)
            if linha and linha["id_previsao"] == id_prev:
                st.markdown("**Vai ser gravado em eucanutri.validacoes_previsao:**")
                st.dataframe(pd.DataFrame([(k, "—" if v is None else str(v)) for k, v in linha.items()],
                                          columns=["Campo", "Valor"]), hide_index=True, width="stretch")
                st.caption("O técnico (auth.uid()) e a data são preenchidos pela base de dados.")
                b1, b2 = st.columns(2)
                if b1.button("✅ Confirmar e gravar (commit)", type="primary", width="stretch"):
                    try:
                        with st.spinner("A gravar…"):
                            gravada = estado.executar(previsoes.gravar_validacao, linha)
                    except Exception as erro:
                        st.error(f"A validação não foi gravada. {mensagem_erro(erro)}")
                    else:
                        st.session_state.pop(PREPARADA, None)
                        _recarregar()
                        st.session_state[MENSAGEM] = (f"Validação gravada ({gravada.get('decisao')}"
                                                      f"{', apta para treino' if gravada.get('apta_treino') else ''}).")
                        st.rerun()
                if b2.button("Cancelar", width="stretch"):
                    st.session_state.pop(PREPARADA, None)
                    st.rerun()

with aba_campo:
    st.caption("Visitas feitas só com o questionário, sem previsão da IA. Reveja a fotografia e as respostas, ajuste a "
               "decisão e grave em eucanutri.validacoes_campo.")
    if st.button("↻ Atualizar lista", key="valc_atualizar"):
        _recarregar()
        st.rerun()
    if not sem_previsao:
        st.info("Não há fotografias de visitas por validar.")
    else:
        por_foto = {f["id_foto"]: f for f in sem_previsao}
        id_foto = st.selectbox("Fotografia / visita", list(por_foto), key="valc_escolha", format_func=lambda i: _rotulo_foto(por_foto[i]))
        f = por_foto[id_foto]
        classe_hip = previsoes.classe_da_hipotese(f.get("hipotese_tecnico"))
        c_img, c_info = st.columns([1, 1.3], gap="medium")
        with c_img, tema.cartao("valc_img"):
            tema.titulo_cartao("Fotografia", f.get("filename") or id_foto)
            chave_img = f"valc_img_{id_foto}"
            if f.get("photo_path") and chave_img not in st.session_state:
                try:
                    st.session_state[chave_img] = estado.executar(previsoes.descarregar_foto, f["photo_path"])
                except Exception as erro:
                    st.session_state[chave_img] = None
                    st.warning(f"Imagem indisponível: {mensagem_erro(erro)}")
            if st.session_state.get(chave_img):
                st.image(st.session_state[chave_img], width="stretch")
            elif not f.get("photo_path"):
                st.warning("Esta fotografia não tem ficheiro no Storage: só é possível rejeitá-la ou marcá-la como inconclusiva.")
        with c_info, tema.cartao("valc_info"):
            tema.titulo_cartao("Visita", f.get("id_visita_verif_carencia"))
            st.markdown(
                f"**Talhão** {f.get('id_parcela') or '—'} · {f.get('regiao') or ''}  \n"
                f"**Visita** {str(f.get('dt_visita') or '—')[:16].replace('T', ' ')} · {f.get('responsavel_registo') or '—'}  \n"
                f"**Hipótese do técnico** {f.get('hipotese_tecnico') or '—'}"
                + (f" → classe {classe_hip}" if classe_hip else " (sem classe equivalente)"))
            if f.get("foto_latitude") is not None and f.get("foto_longitude") is not None:
                st.caption(f"Localização da fotografia: {float(f['foto_latitude']):.5f}, {float(f['foto_longitude']):.5f}")
            visita = next(iter(estado.base().linhas("visitas_verif_carencia",
                                                    id_visita_verif_carencia=f.get("id_visita_verif_carencia"))), None)
            with st.expander("Respostas do questionário da visita", expanded=True):
                if not visita:
                    st.caption("Visita não encontrada na cópia local dos dados. Use 'Atualizar dados' na barra lateral.")
                for secao in SECOES if visita else []:
                    preenchidos = [(c.rotulo, visita.get(c.coluna)) for c in secao.campos if visita.get(c.coluna) not in (None, "")]
                    if preenchidos:
                        st.markdown(f"**{secao.titulo}**")
                        st.dataframe(pd.DataFrame(preenchidos, columns=["Campo", "Valor"]), hide_index=True, width="stretch")
            with st.expander("Contexto externo guardado (CE01–CE12)"):
                try:
                    ce = estado.executar(previsoes.contexto_externo_visita, f["id_visita_verif_carencia"])
                except Exception as erro:
                    ce = []
                    st.caption(f"Indisponível: {mensagem_erro(erro)}")
                if ce:
                    quadro = pd.DataFrame(ce)
                    st.dataframe(quadro[[c for c in ("codigo", "condicao", "estado", "evidencia") if c in quadro]],
                                 hide_index=True, width="stretch")
                else:
                    st.caption("Sem contexto externo guardado para esta visita.")

        with tema.cartao("valc_form"):
            tema.titulo_cartao("Decisão do técnico", "Validação direta (sem IA)")
            with st.form(f"form_campo_{id_foto}"):
                decisao_c = st.radio("Decisão", list(previsoes.DECISOES_CAMPO), format_func=previsoes.DECISOES_CAMPO.get,
                                     horizontal=True, index=0 if classe_hip else 1, key=f"valc_dec_{id_foto}")
                classe_c = st.selectbox("Classe final (confirmada ou corrigida)", CLASSES, key=f"valc_cls_{id_foto}",
                                        index=CLASSES.index(classe_hip) if classe_hip else None,
                                        placeholder="Escolha a classe")
                fundamento_c = st.text_area("Fundamento técnico", placeholder="Obrigatório numa correção ou rejeição",
                                            key=f"valc_fund_{id_foto}")
                c1, c2 = st.columns(2)
                tecnico_c = c1.text_input("Técnico", value=estado.nome_tecnico(), key=f"valc_tec_{id_foto}")
                apta_c = c2.checkbox("Fotografia adequada para treino do modelo", key=f"valc_apta_{id_foto}")
                preparar_c = st.form_submit_button("Preparar validação (visita sem IA)", width="stretch")
            if preparar_c:
                erros = previsoes.erros_validacao_campo(decisao_c, classe_c, classe_hip, fundamento_c, apta_c, tecnico_c)
                if erros:
                    st.session_state.pop(PREPARADA_CAMPO, None)
                    for e in erros:
                        st.error(e)
                else:
                    st.session_state[PREPARADA_CAMPO] = previsoes.linha_validacao_campo(
                        id_foto, decisao_c, classe_c, fundamento_c, apta_c, tecnico_c, estado.sessao().user_id)

            linha_c = st.session_state.get(PREPARADA_CAMPO)
            if linha_c and linha_c["id_foto"] == id_foto:
                st.markdown("**Vai ser gravado em eucanutri.validacoes_campo:**")
                st.dataframe(pd.DataFrame([(k, "—" if v is None else str(v)) for k, v in linha_c.items()],
                                          columns=["Campo", "Valor"]), hide_index=True, width="stretch")
                st.caption("A data da validação (validado_em) é preenchida pela base de dados.")
                b1, b2 = st.columns(2)
                if b1.button("✅ Gravar validação (commit)", type="primary", width="stretch", key="valc_commit"):
                    try:
                        with st.spinner("A gravar…"):
                            gravada = estado.executar(previsoes.gravar_validacao_campo, linha_c)
                    except Exception as erro:
                        st.error(f"A validação não foi gravada. {mensagem_erro(erro)}")
                    else:
                        st.session_state.pop(PREPARADA_CAMPO, None)
                        _recarregar()
                        st.session_state[MENSAGEM] = (f"Validação da visita gravada ({gravada.get('decisao')}"
                                                      f"{', apta para treino' if gravada.get('apta_treino') else ''}).")
                        st.rerun()
                if b2.button("Cancelar", width="stretch", key="valc_cancelar"):
                    st.session_state.pop(PREPARADA_CAMPO, None)
                    st.rerun()

    with st.expander("Últimas validações diretas (validacoes_campo)"):
        recentes_campo = _ler(previsoes.validacoes_campo_recentes, "val_campo_recentes", EXTENSAO_CAMPO)
        if recentes_campo:
            q = pd.DataFrame(recentes_campo)
            st.dataframe(q[[c for c in ("validado_em", "decisao", "classe_validada", "apta_treino", "tecnico_nome",
                                        "fundamento", "id_foto") if c in q]], hide_index=True, width="stretch")
        else:
            st.caption("Sem validações diretas registadas.")

with aba_treino:
    elegiveis = _ler(previsoes.elegiveis_treino, "val_elegiveis", EXTENSAO_CAMPO)
    st.caption("Uma linha por fotografia: vale a última revisão. classe_treino é o rótulo para o próximo treino; "
               "origem_rotulo indica se vem de uma previsão da IA (previsao_ia) ou da validação direta de uma visita "
               "(campo_direto).")
    if elegiveis:
        tabela = pd.DataFrame(elegiveis)
        if "origem_rotulo" in tabela:
            m1, m2, m3 = st.columns(3)
            m1.metric("Total elegíveis", len(tabela))
            m2.metric("Previsão IA", int((tabela["origem_rotulo"] == "previsao_ia").sum()))
            m3.metric("Campo direto", int((tabela["origem_rotulo"] == "campo_direto").sum()))
        st.dataframe(tabela[[c for c in ("classe_treino", "origem_rotulo", "decisao", "classe_prevista", "modelo",
                                         "id_parcela", "tecnico_nome", "validado_em", "photo_path") if c in tabela]],
                     hide_index=True, width="stretch")
        if "origem_rotulo" in tabela:
            st.bar_chart(pd.crosstab(tabela["classe_treino"], tabela["origem_rotulo"]))
        else:
            st.bar_chart(tabela["classe_treino"].value_counts())
        st.download_button("Descarregar lista (CSV)", tabela.to_csv(index=False).encode("utf-8"),
                           "exemplos_elegiveis_treino.csv", "text/csv")
    else:
        st.info("Ainda não há exemplos elegíveis para treino.")

with aba_hist:
    recentes = _ler(previsoes.validacoes_recentes, "val_recentes")
    if recentes:
        st.dataframe(pd.DataFrame(recentes)[["validado_em", "decisao", "classe_validada", "apta_treino", "tecnico_nome",
                                             "fundamento", "id_previsao"]], hide_index=True, width="stretch")
    else:
        st.info("Sem validações registadas.")
