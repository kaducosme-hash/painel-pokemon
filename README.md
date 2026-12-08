# Escolha seu Pokémon

Como os tipos e os atributos dos 151 primeiros Pokémon podem ajudar a selecionar opções para enfrentar um adversário escolhido?

## Executar no computador

Abra o terminal na pasta deste projeto. No Windows, execute estes comandos em um ambiente com Python instalado. Em outros sistemas, pode ser necessário usar `python3` no lugar de `python`.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

O Streamlit imprime o endereço local do painel. Os dois arquivos JSON já estão na pasta `dados`. O painel lê esses arquivos ao abrir e usa os mesmos registros durante a consulta e a comparação.

## Demonstrar no vídeo

1. Selecione **Charizard** e abra o quadro de fraquezas. Pedra aparece com fator **4×** porque tem vantagem contra Fogo e Voador.
2. Compare **Rhydon** e **Aerodactyl**, que vêm selecionados nesse exemplo. Rhydon tem **120 de defesa base** e Aerodactyl tem **130 de velocidade base**.
3. Troque o campo **Priorizar** para mostrar como o critério muda a ordem da tabela. O gráfico mostra os três atributos de cada Pokémon escolhido.

## Como a seleção funciona

Para cada candidato, o programa acha o maior fator de um ataque hipotético dos próprios tipos contra o adversário. Ele faz a mesma conta no sentido inverso. Contra um Pokémon com dois tipos, os fatores são multiplicados.

Entram na lista candidatos com fator ofensivo acima de 1×. O filtro de vulnerabilidade retira candidatos cujo maior fator recebido fica acima de 1×. Um fator de 1× indica uma relação neutra. O atributo escolhido define a ordem da lista.

O modelo representa uma comparação teórica de tipos e atributos base. Os ataques são hipotéticos. Movimentos aprendidos, níveis, habilidades e itens ficam fora do modelo.

## Organização

- `base_pokemon.py` tem as classes `Pokemon` e `AnalisadorPokemon` usadas no Colab.
- `selecao.py` tem `TabelaTipos` e `SeletorPokemon`, que calculam fatores e selecionam candidatos.
- `app.py` usa essas classes e apresenta os resultados no Streamlit.

```mermaid
classDiagram
    AnalisadorPokemon "1" o-- "0..151" Pokemon
    SeletorPokemon --> AnalisadorPokemon
    SeletorPokemon --> TabelaTipos
```

## Dados e publicação

Os JSONs foram gerados a partir das tabelas públicas de [PokéAPI](https://github.com/PokeAPI/pokeapi/tree/master/data/v2/csv), consultadas em 07/12/2026. O conjunto usa os IDs de 1 a 151, seus tipos e atributos base atuais e as relações de efetividade dos 18 tipos. Os dados têm o mesmo formato dos arquivos produzidos no Colab.

Para publicar, coloque o conteúdo desta pasta num repositório GitHub, mantendo a pasta `dados`. No [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), selecione o repositório e informe `app.py` como arquivo principal. Abra o endereço publicado em uma janela anônima para conferir a experiência de quem recebe o link.
