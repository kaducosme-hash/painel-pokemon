import json
from os.path import exists
from time import sleep
from urllib.request import Request, urlopen
from urllib.error import URLError


class Pokemon:
    def __init__(self, numero, nome, tipos, ataque, defesa, velocidade):
        self.numero = numero
        self.nome = nome
        self.tipos = tipos
        self.ataque = ataque
        self.defesa = defesa
        self.velocidade = velocidade


class AnalisadorPokemon:
    def __init__(self):
        self.pokemons = []

    def buscar_pokemon(self, numero):
        # Se o objeto já está na lista, não preciso consultá-lo outra vez.
        for pokemon in self.pokemons:
            if pokemon.numero == numero:
                return True

        url = "https://pokeapi.co/api/v2/pokemon/" + str(numero) + "/"
        pedido = Request(url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; ProjetoComp2/1.0)",
            "Accept": "application/json"
        })

        try:
            with urlopen(pedido, timeout=20) as resposta:
                dados = json.load(resposta)
        except (URLError, TimeoutError) as erro:
            print("Não consegui consultar o Pokémon", numero)
            print("Motivo:", erro)
            return False
        except json.JSONDecodeError:
            print("A resposta da API não é um JSON válido.")
            return False

        tipos = []
        for item in dados["types"]:
            tipos.append(item["type"]["name"])

        atributos = {}
        for item in dados["stats"]:
            nome = item["stat"]["name"]
            atributos[nome] = item["base_stat"]

        pokemon = Pokemon(dados["id"], dados["name"], tipos,
                          atributos["attack"], atributos["defense"],
                          atributos["speed"])
        self.pokemons.append(pokemon)
        return True

    def salvar_json(self, caminho):
        registros = []

        for pokemon in self.pokemons:
            registro = {
                "numero": pokemon.numero,
                "nome": pokemon.nome,
                "tipos": pokemon.tipos,
                "ataque": pokemon.ataque,
                "defesa": pokemon.defesa,
                "velocidade": pokemon.velocidade
            }
            registros.append(registro)

        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False, indent=2)

    def ler_json(self, caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                registros = json.load(arquivo)

            if not isinstance(registros, list):
                print("O JSON precisa conter uma lista de Pokémon.")
                return False

            pokemons_lidos = []
            numeros_lidos = []

            for registro in registros:
                numero = registro["numero"]
                if type(numero) is not int or numero not in range(1, 152):
                    print("O arquivo tem um número de Pokémon inválido.")
                    return False
                if numero in numeros_lidos:
                    print("O arquivo tem um número de Pokémon repetido.")
                    return False

                tipos = registro["tipos"]
                if not isinstance(tipos, list) or len(tipos) == 0:
                    print("O arquivo tem uma lista de tipos inválida.")
                    return False

                # Removo tipos repetidos para não contar o mesmo Pokémon duas vezes.
                tipos_sem_repeticao = []
                for tipo in tipos:
                    if not isinstance(tipo, str) or tipo == "":
                        print("O arquivo tem um tipo inválido.")
                        return False
                    if tipo not in tipos_sem_repeticao:
                        tipos_sem_repeticao.append(tipo)

                for atributo in ["ataque", "defesa", "velocidade"]:
                    if type(registro[atributo]) is not int or registro[atributo] < 0:
                        print("O arquivo tem um atributo inválido.")
                        return False

                pokemon = Pokemon(numero, registro["nome"], tipos_sem_repeticao,
                                  registro["ataque"], registro["defesa"],
                                  registro["velocidade"])
                pokemons_lidos.append(pokemon)
                numeros_lidos.append(numero)

        except FileNotFoundError:
            print("Não encontrei o arquivo:", caminho)
            return False
        except json.JSONDecodeError:
            print("O arquivo não contém um JSON válido:", caminho)
            return False
        except (KeyError, TypeError):
            print("O arquivo não tem os campos esperados para os Pokémon.")
            return False

        self.pokemons = pokemons_lidos
        print("Pokémon recuperados do arquivo:", len(self.pokemons))
        return True

    def numeros_faltantes(self):
        numeros_presentes = []
        for pokemon in self.pokemons:
            numeros_presentes.append(pokemon.numero)

        faltantes = []
        for numero in range(1, 152):
            if numero not in numeros_presentes:
                faltantes.append(numero)
        return faltantes

    def coletar_151(self, caminho):
        faltantes = self.numeros_faltantes()
        print("Pokémon que ainda precisam ser consultados:", len(faltantes))

        for numero in faltantes:
            if self.buscar_pokemon(numero):
                self.salvar_json(caminho)
                print("Coletados:", len(self.pokemons), "de 151")
                sleep(0.2)
            else:
                print("A coleta parou. Execute esta célula novamente para retomar.")
                return False

        print("Os 151 Pokémon estão disponíveis.")
        return True

    def medias_por_tipo(self):
        # Primeiro descubro quais tipos estão presentes nos dados.
        tipos = []
        for pokemon in self.pokemons:
            for tipo in pokemon.tipos:
                if tipo not in tipos:
                    tipos.append(tipo)

        medias = {}

        # Depois calculo um grupo de cada vez.
        for tipo in tipos:
            quantidade = 0
            soma_ataque = 0
            soma_defesa = 0
            soma_velocidade = 0

            for pokemon in self.pokemons:
                if tipo in pokemon.tipos:
                    quantidade += 1
                    soma_ataque += pokemon.ataque
                    soma_defesa += pokemon.defesa
                    soma_velocidade += pokemon.velocidade

            medias[tipo] = {
                "quantidade": quantidade,
                "ataque": soma_ataque / quantidade,
                "defesa": soma_defesa / quantidade,
                "velocidade": soma_velocidade / quantidade
            }

        return medias

    def mostrar_analise(self):
        if len(self.numeros_faltantes()) > 0:
            print("Ainda faltam Pokémon. Termine a coleta antes da análise final.")
            return

        medias = self.medias_por_tipo()
        maior_ataque = -1
        tipos_maior_ataque = []

        print("Tipo | Quantidade | Ataque médio | Defesa média | Velocidade média")

        for tipo in medias:
            valores = medias[tipo]
            print(tipo, "|", valores["quantidade"], "|",
                  round(valores["ataque"], 2), "|",
                  round(valores["defesa"], 2), "|",
                  round(valores["velocidade"], 2))

            if valores["ataque"] > maior_ataque:
                maior_ataque = valores["ataque"]
                tipos_maior_ataque = [tipo]
            elif valores["ataque"] == maior_ataque:
                tipos_maior_ataque.append(tipo)

        print("\nTipo(s) com maior média de ataque:", ", ".join(tipos_maior_ataque))
        print("Média de ataque:", round(maior_ataque, 2))

    def conferir_tipo(self, tipo):
        # Mostro os valores usados no cálculo, como uma conferência da média.
        soma = 0
        quantidade = 0

        print("\nConferência do ataque do tipo:", tipo)
        for pokemon in self.pokemons:
            if tipo in pokemon.tipos:
                print(pokemon.nome, "- ataque:", pokemon.ataque)
                soma += pokemon.ataque
                quantidade += 1

        if quantidade > 0:
            print("Soma:", soma)
            print("Quantidade:", quantidade)
            print("Média:", soma, "/", quantidade, "=", round(soma / quantidade, 2))
        else:
            print("Esse tipo não aparece nos dados carregados.")


