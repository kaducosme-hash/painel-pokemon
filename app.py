from pathlib import Path

import streamlit as st

from base_pokemon import AnalisadorPokemon
from selecao import SeletorPokemon, TabelaTipos, TIPOS


PASTA_DADOS = Path(__file__).resolve().parent / "dados"

NOMES_TIPOS = {
    "normal": "Normal", "fire": "Fogo", "water": "Água",
    "electric": "Elétrico", "grass": "Planta", "ice": "Gelo",
    "fighting": "Lutador", "poison": "Venenoso", "ground": "Terrestre",
    "flying": "Voador", "psychic": "Psíquico", "bug": "Inseto",
    "rock": "Pedra", "ghost": "Fantasma", "dragon": "Dragão",
    "dark": "Sombrio", "steel": "Aço", "fairy": "Fada",
}

ATRIBUTOS = {"Ataque": "ataque", "Defesa": "defesa", "Velocidade": "velocidade"}


def carregar_dados():
    analisador = AnalisadorPokemon()
    if not analisador.ler_json(PASTA_DADOS / "pokemon_151.json"):
        raise ValueError("Confira o arquivo pokemon_151.json na pasta dados.")
    if analisador.numeros_faltantes():
        raise ValueError("O arquivo precisa conter os 151 Pokémon.")

    tabela = TabelaTipos()
    if not tabela.ler_json(PASTA_DADOS / "tipos_pokemon.json") or not tabela.completa():
        raise ValueError("Confira as relações dos 18 tipos em tipos_pokemon.json.")

    return analisador, tabela


def nomes_dos_tipos(tipos):
    nomes = []
    for tipo in tipos:
        nomes.append(NOMES_TIPOS[tipo])
    return ", ".join(nomes)


def texto_fator(fator):
    return format(fator, "g").replace(".", ",") + "×"


def mostrar_adversario(adversario, tabela):
    st.subheader(adversario.nome.title())
    st.write(nomes_dos_tipos(adversario.tipos))
    ataque, defesa, velocidade = st.columns(3)
    ataque.metric("Ataque base", adversario.ataque)
    defesa.metric("Defesa base", adversario.defesa)
    velocidade.metric("Velocidade base", adversario.velocidade)

    with st.expander("Fraquezas, resistências e imunidades"):
        linhas = []
        for tipo in TIPOS:
            fator = tabela.multiplicador(tipo, adversario.tipos)
            if fator > 1:
                categoria = "Fraqueza"
            elif fator == 0:
                categoria = "Imunidade"
            elif fator < 1:
                categoria = "Resistência"
            else:
                continue

            linhas.append({
                "Tipo do ataque": NOMES_TIPOS[tipo],
                "Fator": texto_fator(fator),
                "Efeito": categoria,
            })
        if linhas:
            st.dataframe(linhas, hide_index=True)
        else:
            st.write("Todos os tipos de ataque têm fator neutro contra este adversário.")


def linha_candidato(candidato):
    pokemon = candidato["pokemon"]
    return {
        "Pokémon": pokemon.nome.title(),
        "Tipos": nomes_dos_tipos(pokemon.tipos),
        "Ataque": pokemon.ataque,
        "Defesa": pokemon.defesa,
        "Velocidade": pokemon.velocidade,
        "A favor": texto_fator(candidato["fator_ataque"]),
        "Tipo a favor": nomes_dos_tipos(candidato["tipos_ataque"]),
        "Contra": texto_fator(candidato["fator_retorno"]),
        "Tipo do adversário": nomes_dos_tipos(candidato["tipos_retorno"]),
    }


def mostrar_comparacao(linhas, adversario):
    st.subheader("Compare os candidatos")
    por_nome = {}
    for linha in linhas:
        por_nome[linha["Pokémon"]] = linha

    opcoes = sorted(por_nome)
    if adversario.nome == "charizard" and "Rhydon" in por_nome and "Aerodactyl" in por_nome:
        iniciais = ["Rhydon", "Aerodactyl"]
    else:
        iniciais = [linha["Pokémon"] for linha in linhas[:2]]

    escolhidos = st.multiselect(
        "Escolha até dois Pokémon", opcoes, default=iniciais, max_selections=2
    )
    if not escolhidos:
        st.caption("Selecione um ou dois candidatos para ver o gráfico.")
        return

    dados_grafico = []
    for nome in escolhidos:
        for atributo in ATRIBUTOS:
            dados_grafico.append({
                "Pokémon": nome,
                "Atributo": atributo,
                "Valor base": por_nome[nome][atributo],
            })

    st.bar_chart(
        dados_grafico, x="Atributo", y="Valor base", color="Pokémon",
        stack=False, height=300,
    )
    st.dataframe([por_nome[nome] for nome in escolhidos], hide_index=True)


def main():
    st.set_page_config(page_title="Escolha seu Pokémon", layout="wide")
    st.title("Escolha seu Pokémon")
    st.write("Compare os 151 primeiros Pokémon para encontrar opções contra um adversário.")

    try:
        analisador, tabela = carregar_dados()
    except (OSError, ValueError) as erro:
        st.error(str(erro))
        return

    seletor = SeletorPokemon(analisador, tabela)
    nomes = []
    for pokemon in sorted(analisador.pokemons, key=lambda pokemon: pokemon.numero):
        nomes.append(pokemon.nome)

    campo_adversario, campo_prioridade = st.columns(2)
    nome = campo_adversario.selectbox(
        "Adversário", nomes, index=nomes.index("charizard"), format_func=str.title
    )
    prioridade = campo_prioridade.selectbox("Priorizar", list(ATRIBUTOS))
    evitar_fraqueza = st.checkbox(
        "Excluir candidatos vulneráveis aos tipos do adversário", value=True
    )
    adversario = seletor.procurar(nome)

    try:
        candidatos = seletor.selecionar(adversario, ATRIBUTOS[prioridade], evitar_fraqueza)
    except ValueError as erro:
        st.error(str(erro))
        return

    mostrar_adversario(adversario, tabela)
    st.subheader("Opções contra " + adversario.nome.title())
    st.caption(
        "Todos os candidatos têm ao menos um tipo com fator ofensivo acima de 1×. "
        "A ordem segue o atributo base escolhido."
    )

    if candidatos:
        st.write(f"**{len(candidatos)} opções** com os filtros atuais")
        linhas = []
        for candidato in candidatos:
            linhas.append(linha_candidato(candidato))

        st.dataframe(linhas, hide_index=True)
        st.caption(
            "A favor mostra o maior fator do candidato contra o adversário. "
            "Contra mostra o maior fator no sentido inverso. Um fator de 1× é neutro."
        )
        mostrar_comparacao(linhas, adversario)
    else:
        st.info("Nenhum candidato atende aos filtros. Experimente mudar o adversário ou desmarcar o filtro de vulnerabilidade.")

    st.caption(
        "A comparação usa ataques hipotéticos dos próprios tipos dos Pokémon e atributos base. "
        "É uma análise teórica de efetividade. [Fonte dos dados](https://github.com/PokeAPI/pokeapi/tree/master/data/v2/csv)"
    )


if __name__ == "__main__":
    main()
