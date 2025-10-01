# Importa tudo da biblioteca ANTLR4 (lexers, parsers, streams etc.)
from antlr4 import *
# Importa o lexer gerado pelo ANTLR para Python 3
from generated.Python3Lexer import Python3Lexer
# Importa o parser gerado pelo ANTLR para Python 3
from generated.Python3Parser import Python3Parser
# Importa módulos do sistema operacional
import sys
import os
import re   #


# Define a classe que fará análise léxica e sintática de código Python
class PythonAnalyzer:
    # Dicionário com expressões regulares conhecidas para tipos básicos de token
    TOKEN_REGEX = {
        "NAME": r"[a-zA-Z_][a-zA-Z0-9_]*",                  # Identificadores válidos (nomes de variáveis, funções)
        "NUMBER": r"[0-9]+(\.[0-9]+)?",                     # Números inteiros ou decimais
        "STRING": r"(['\"])(?:(?=(\\?))\2.)*?\1"            # Strings entre aspas simples ou duplas
    }

    # Método inicializador da classe (construtor)
    def __init__(self, filepath, verbose=True):
        self.filepath = filepath  # Caminho para o arquivo Python que será analisado
        self.verbose = verbose    # Flag para mostrar informações detalhadas

    # Método principal para executar a análise
    def analyze(self):
        # Carrega o conteúdo do arquivo
        input_stream = self.load_file()

        # Realiza a análise léxica (gera tokens) e guarda informações
        lexer, stream, lexema_token_table, token_expressions = self.lexical_analysis(input_stream)

        # Se verbose for True, imprime tabelas e cadeias de tokens
        if self.verbose:
            self.print_token_table(lexema_token_table)    # Imprime tabela de tokens
            self.print_token_chain(lexema_token_table)    # Imprime sequência de tokens
            self.print_identifiers(token_expressions)     # Imprime expressões regulares usadas

        # Realiza a análise sintática (parsing) e gera a árvore de análise
        tree = self.syntactic_analysis(stream)
        return tree  # Retorna a árvore sintática

    # Método para carregar o conteúdo do arquivo
    def load_file(self):
        if not os.path.exists(self.filepath):  # Verifica se o arquivo existe
            print(f"[ERRO] Arquivo {self.filepath} não encontrado.")  # Mensagem de erro
            sys.exit(1)  # Encerra o programa com código de erro
        return FileStream(self.filepath, encoding="utf-8")  # Retorna stream de leitura UTF-8

    # Método para realizar análise léxica (gerar tokens)
    def lexical_analysis(self, input_stream):
        lexer = Python3Lexer(input_stream)  # Cria lexer ANTLR para Python 3
        stream = CommonTokenStream(lexer)   # Cria stream de tokens
        stream.fill()                        # Gera todos os tokens

        lexema_token_table = []    # Lista para armazenar pares (lexema, classe de token)
        token_expressions = {}     # Dicionário para armazenar expressões regulares usadas

        # Percorre todos os tokens gerados
        for token in stream.tokens:
            if token.type <= 0:  # Ignora tokens inválidos ou EOF
                continue

            lexema = token.text  # Texto original do token
            classe = lexer.symbolicNames[token.type]  # Nome da classe do token
            lexema_token_table.append((lexema, classe))  # Adiciona à tabela

            # Se ainda não registrou expressão regular para a classe, adiciona
            if classe not in token_expressions:
                regex = self.TOKEN_REGEX.get(classe, f"[{re.escape(lexema)}]")
                # Usa regex conhecida ou cria regex literal para o lexema
                token_expressions[classe] = regex

        return lexer, stream, lexema_token_table, token_expressions  # Retorna resultados

    # Método para imprimir tabela de tokens
    def print_token_table(self, lexema_token_table):
        print("\n=== TABELA DE TOKENS ===")
        print(f"{'Lexema':<20} {'Classe de Token':<20}")
        print("-" * 40)
        for lexema, classe in lexema_token_table:  # Percorre todos os tokens
            print(f"{lexema:<20} {classe:<20}")    # Imprime formato tabular

    # Método para imprimir cadeia de tokens (sequência lida)
    def print_token_chain(self, lexema_token_table):
        print("\n=== CADEIA DE TOKENS ===")
        for lexema, classe in lexema_token_table:
            print(f"<{classe}, {lexema}>")  # Formato clássico de tokenização

    # Método para imprimir identificadores e suas expressões regulares
    def print_identifiers(self, token_expressions):
        print("\n=== Identificadores e Expressões Regulares ===")
        for classe, regex in token_expressions.items():
            print(f"({classe}) → {regex}")

    # Método para realizar análise sintática
    def syntactic_analysis(self, stream):
        parser = Python3Parser(stream)  # Cria parser ANTLR para Python 3
        parser.buildParseTrees = True    # Habilita construção da árvore sintática

        try:
            tree = parser.file_input()   # Analisa o conteúdo como entrada de arquivo Python
        except Exception as e:
            print(f"[ERRO] Falha na análise sintática: {e}")  # Mensagem em caso de erro
            sys.exit(1)  # Encerra o programa

        if self.verbose:
            print("\n=== ÁRVORE SINTÁTICA ORGANIZADA ===")
            self.print_parse_tree(tree, parser)  # Imprime árvore sintática

        return tree  # Retorna árvore sintática

    # Método recursivo para imprimir árvore sintática
    def print_parse_tree(self, tree, parser, level=0):
        indent = "  " * level  # Indentação para visualizar hierarquia
        if isinstance(tree, TerminalNode):  # Se for nó terminal (token)
            print(f"{indent}{tree.getSymbol().text} ({parser.symbolicNames[tree.getSymbol().type]})")
            return

        # Obtém o nome da regra da árvore
        rule_name = parser.ruleNames[tree.getRuleIndex()] if hasattr(tree, "getRuleIndex") and tree.getRuleIndex() >= 0 else str(tree)
        print(f"{indent}{rule_name}")

        # Percorre filhos do nó recursivamente
        for child in tree.getChildren():
            self.print_parse_tree(child, parser, level + 1)


# Bloco principal do programa
if __name__ == "__main__":
    if len(sys.argv) != 2:  # Verifica se usuário passou argumento correto
        print("Uso: python analisador.py <arquivo.py>")
        sys.exit(1)  # Encerra o programa com código de erro

    analyzer = PythonAnalyzer(sys.argv[1], verbose=True)  # Cria objeto analisador
    analyzer.analyze()  # Executa análise léxica e sintática
