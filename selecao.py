import json
from os.path import exists
from time import sleep
from urllib.request import Request, urlopen
from urllib.error import URLError
from base_pokemon import AnalisadorPokemon


TIPOS = [
    "normal", "fire", "water", "electric", "grass", "ice",
    "fighting", "poison", "ground", "flying", "psychic", "bug",
    "rock", "ghost", "dragon", "dark", "steel", "fairy"
]

CAMPOS = ["no_damage_to", "half_damage_to", "double_damage_to"]


class TabelaTipos:
    def __init__(self):
        self.relacoes = {}

    def ler_json(self, caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

            if not isinstance(dados, dict):
                raise ValueError("Era esperado um dicionário de tipos.")

            for tipo in dados:
                if tipo not in TIPOS:
                    raise ValueError("Tipo não reconhecido: " + tipo)
                for campo in CAMPOS:
                    if not isinstance(dados[tipo][campo], list):
                        raise ValueError("Uma relação de tipos não é uma lista.")
                    for outro_tipo in dados[tipo][campo]:
                        if outro_tipo not in TIPOS:
                            raise ValueError("Uma relação contém um tipo desconhecido.")

        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as erro:
            print("Não consegui ler o arquivo de tipos:", erro)
            return False

        self.relacoes = dados
        return True

    def salvar_json(self, caminho):
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(self.relacoes, arquivo, ensure_ascii=False, indent=2)

    def preparar(self, caminho):
        if exists(caminho):
            if not self.ler_json(caminho):
                return False

        for tipo in TIPOS:
            if tipo in self.relacoes:
                continue

            url = "https://pokeapi.co/api/v2/type/" + tipo + "/"
            pedido = Request(url, headers={
                "User-Agent": "Mozilla/5.0 (compatible; ProjetoComp2/1.0)",
                "Accept": "application/json"
            })

            try:
                with urlopen(pedido, timeout=20) as resposta:
                    dados = json.load(resposta)

                relacoes = {}
                for campo in CAMPOS:
                    nomes = []
                    for item in dados["damage_relations"][campo]:
                        nomes.append(item["name"])
                    relacoes[campo] = nomes

            except (URLError, TimeoutError, json.JSONDecodeError, KeyError, TypeError) as erro:
                print("Não consegui consultar as relações do tipo", tipo)
                print("Motivo:", erro)
                print("Execute esta célula novamente para retomar.")
                return False

            self.relacoes[tipo] = relacoes
            self.salvar_json(caminho)
            print("Tipo consultado:", tipo)
            sleep(0.2)

        print("Relações dos 18 tipos disponíveis.")
        return True

    def completa(self):
        for tipo in TIPOS:
            if tipo not in self.relacoes:
                return False
        return True

    def multiplicador(self, tipo_ataque, tipos_defensor):
        if tipo_ataque not in self.relacoes:
            raise ValueError("Faltam as relações do tipo " + tipo_ataque)

        resultado = 1
        relacoes = self.relacoes[tipo_ataque]

        # Para dois tipos defensores, multiplico os dois fatores.
        for tipo_defensor in tipos_defensor:
            if tipo_defensor not in TIPOS:
                raise ValueError("Tipo defensor desconhecido.")

            if tipo_defensor in relacoes["no_damage_to"]:
                fator = 0
            elif tipo_defensor in relacoes["double_damage_to"]:
                fator = 2
            elif tipo_defensor in relacoes["half_damage_to"]:
                fator = 0.5
            else:
                fator = 1

            resultado *= fator

        return resultado


class SeletorPokemon:
    def __init__(self, analisador, tabela):
        self.analisador = analisador
        self.tabela = tabela

    def procurar(self, nome_ou_numero):
        busca = str(nome_ou_numero).strip().lower()
        for pokemon in self.analisador.pokemons:
            if pokemon.nome == busca or str(pokemon.numero) == busca:
                return pokemon
        return None

    def melhor_tipo_de_ataque(self, atacante, defensor):
        maior_fator = -1
        melhores_tipos = []

        # Comparo ataques hipotéticos dos tipos do próprio atacante.
        for tipo in atacante.tipos:
            fator = self.tabela.multiplicador(tipo, defensor.tipos)
            if fator > maior_fator:
                maior_fator = fator
                melhores_tipos = [tipo]
            elif fator == maior_fator:
                melhores_tipos.append(tipo)

        return melhores_tipos, maior_fator

    def mostrar_defesa(self, adversario):
        print("Adversário:", adversario.nome)
        print("Tipos:", ", ".join(adversario.tipos))
        print("Ataque:", adversario.ataque, "| Defesa:", adversario.defesa,
              "| Velocidade:", adversario.velocidade)
        print("\nEfeito de cada tipo de ataque contra esse adversário:")

        for tipo in TIPOS:
            fator = self.tabela.multiplicador(tipo, adversario.tipos)
            if fator == 0:
                descricao = "imunidade"
            elif fator < 1:
                descricao = "resistência"
            elif fator > 1:
                descricao = "fraqueza"
            else:
                descricao = "neutro"
            print(tipo, "|", fator, "x |", descricao)

    # Estas funções indicam qual valor usar para ordenar a lista.
    def valor_ataque(self, candidato):
        return candidato["pokemon"].ataque

    def valor_defesa(self, candidato):
        return candidato["pokemon"].defesa

    def valor_velocidade(self, candidato):
        return candidato["pokemon"].velocidade

    def selecionar(self, adversario, atributo="ataque", evitar_fraqueza=True):
        if len(self.analisador.numeros_faltantes()) > 0:
            raise ValueError("Carregue os 151 Pokémon antes da seleção final.")
        if not self.tabela.completa():
            raise ValueError("Carregue as relações dos 18 tipos antes da seleção.")
        if atributo not in ["ataque", "defesa", "velocidade"]:
            raise ValueError("Escolha ataque, defesa ou velocidade.")

        candidatos = []
        for pokemon in self.analisador.pokemons:
            if pokemon.numero == adversario.numero:
                continue

            tipos_ataque, fator_ataque = self.melhor_tipo_de_ataque(pokemon, adversario)
            tipos_retorno, fator_retorno = self.melhor_tipo_de_ataque(adversario, pokemon)

            # Só entram candidatos com alguma vantagem ofensiva de tipo.
            if fator_ataque <= 1:
                continue

            # Esta opção exclui candidatos fracos a algum tipo do adversário.
            # Fator 1 (neutro) é aceito; não significa resistência.
            if evitar_fraqueza and fator_retorno > 1:
                continue

            candidatos.append({
                "pokemon": pokemon,
                "tipos_ataque": tipos_ataque,
                "fator_ataque": fator_ataque,
                "tipos_retorno": tipos_retorno,
                "fator_retorno": fator_retorno
            })

        if atributo == "ataque":
            candidatos.sort(key=self.valor_ataque, reverse=True)
        elif atributo == "defesa":
            candidatos.sort(key=self.valor_defesa, reverse=True)
        else:
            candidatos.sort(key=self.valor_velocidade, reverse=True)

        return candidatos

    def mostrar_candidatos(self, candidatos, atributo, evitar_fraqueza, limite=5):
        print("\nCandidatos encontrados:", len(candidatos))
        print("Ordem: maior", atributo, "base.")
        print("Excluir fraqueza aos tipos do adversário:", evitar_fraqueza)
        print("Filtro ofensivo: pelo menos um tipo de ataque com fator maior que 1.")

        if len(candidatos) == 0:
            print("Nenhum candidato atende aos filtros escolhidos.")
            return

        print("Mostrando até", limite, "opções; empates mantêm a ordem da lista.")
        for candidato in candidatos[:limite]:
            pokemon = candidato["pokemon"]
            print("\nOpção:", pokemon.nome, "| Tipos:", ", ".join(pokemon.tipos))
            print("Ataque:", pokemon.ataque, "| Defesa:", pokemon.defesa,
                  "| Velocidade:", pokemon.velocidade)
            print("Ataque hipotético de", ", ".join(candidato["tipos_ataque"]),
                  "contra o adversário:", candidato["fator_ataque"], "x")
            print("Melhor retorno hipotético do adversário:", candidato["fator_retorno"],
                  "x, com", ", ".join(candidato["tipos_retorno"]))

        print("\nComparação teórica de tipos e atributos-base, sem simular uma batalha.")
        print("Os tipos de ataque são hipóteses; não verificamos movimentos aprendidos.")
        print("Não consideramos nível, potência dos movimentos, habilidades ou itens.")
        print("O atributo escolhido só ordena a lista; não entra no cálculo dos fatores.")


if __name__ == "__main__":
    analisador = AnalisadorPokemon()
    if analisador.ler_json("pokemon_151.json"):
        tabela = TabelaTipos()
        if tabela.preparar("tipos_pokemon.json"):
            seletor = SeletorPokemon(analisador, tabela)
            adversario = seletor.procurar("charizard")
            if adversario is not None:
                seletor.mostrar_defesa(adversario)
                candidatos = seletor.selecionar(adversario, "ataque", True)
                seletor.mostrar_candidatos(candidatos, "ataque", True)
