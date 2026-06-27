import pandas as pd #manual verification of "Demonstração do teorema errado..."
import re
import os
from difflib import SequenceMatcher
from pathlib import Path
import glob
import sys
from collections import defaultdict

class FormulaAnalyzer:
    def __init__(self, csv_path):
        """
        Inicializa o analisador com o caminho do arquivo CSV
        """
        self.csv_path = csv_path
        self.df = None
        self.carregar_csv()
    
    def carregar_csv(self):
        """
        Carrega o arquivo CSV
        """
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"✅ Arquivo carregado com sucesso! {len(self.df)} registros encontrados.")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar o arquivo: {e}")
            return False
    
    def extrair_formulas(self, texto):
        """
        Extrai as fórmulas da coluna verification
        """
        if pd.isna(texto) or not isinstance(texto, str):
            return None, None
        
        # Padrão para capturar as duas fórmulas
        padrao = r'foi:\s*(.+?),\s*porém\s+deveria\s+ser:\s*(.+?)(?:\.|$)'
        match = re.search(padrao, texto, re.IGNORECASE)
        
        if match:
            formula_errada = match.group(1).strip()
            formula_correta = match.group(2).strip()
            return formula_errada, formula_correta
        
        return None, None
    
    def normalizar_formula(self, formula):
        """
        Normaliza a fórmula para comparação (remove espaços extras, etc)
        """
        if not formula:
            return ""
        # Remove espaços extras
        formula = re.sub(r'\s+', ' ', formula.strip())
        # Remove parênteses desnecessários
        formula = re.sub(r'\(([A-Z])\)', r'\1', formula)
        # Remove espaços antes e depois de operadores
        formula = re.sub(r'\s*->\s*', '->', formula)
        formula = re.sub(r'\s*\|\-\s*', '|-', formula)
        return formula
    
    def comparar_formulas(self, formula1, formula2):
        """
        Compara duas fórmulas e retorna o grau de similaridade
        """
        f1_norm = self.normalizar_formula(formula1)
        f2_norm = self.normalizar_formula(formula2)
        
        # Similaridade textual
        similaridade = SequenceMatcher(None, f1_norm, f2_norm).ratio()
        
        # Verifica se são equivalentes (considerando substituições de variáveis)
        variaveis1 = set(re.findall(r'[A-Z]', f1_norm))
        variaveis2 = set(re.findall(r'[A-Z]', f2_norm))
        
        # Se as variáveis são as mesmas e a estrutura é similar
        if variaveis1 == variaveis2 and similaridade > 0.8:
            return True, similaridade
        
        return False, similaridade
    
    def analisar_verifications(self):
        """
        Analisa todas as verifications e identifica padrões
        """
        if self.df is None:
            print("DataFrame não carregado.")
            return None
        
        resultados = []
        for idx, row in self.df.iterrows():
            verification = row.get('verification', '')
            formula_errada, formula_correta = self.extrair_formulas(verification)
            
            if formula_errada and formula_correta:
                equivalente, similaridade = self.comparar_formulas(formula_errada, formula_correta)
                
                resultados.append({
                    'linha': idx,
                    'formula_errada': formula_errada,
                    'formula_correta': formula_correta,
                    'equivalente': equivalente,
                    'similaridade': similaridade,
                    'texto_original': verification,
                    'decisao_usuario': None  # Será preenchido pelo usuário
                })
        
        return resultados
    
    def mostrar_formula_detalhada(self, resultado, numero):
        """
        Mostra uma fórmula com detalhes para revisão
        """
        print("\n" + "="*80)
        print(f"📝 FÓRMULA #{numero}")
        print("="*80)
        print(f"Linha: {resultado['linha']}")
        print(f"Similaridade automática: {resultado['similaridade']:.2%}")
        print(f"Classificação automática: {'✅ EQUIVALENTE' if resultado['equivalente'] else '❌ NÃO EQUIVALENTE'}")
        
        print("\n📌 Texto original:")
        print("-"*40)
        print(resultado['texto_original'])
        
        print("\n📌 Fórmula extraída (ERRADA):")
        print("-"*40)
        print(resultado['formula_errada'])
        
        print("\n📌 Fórmula extraída (CORRETA):")
        print("-"*40)
        print(resultado['formula_correta'])
        
        # Mostra comparação visual
        print("\n📊 Comparação visual:")
        print("-"*40)
        f1_norm = self.normalizar_formula(resultado['formula_errada'])
        f2_norm = self.normalizar_formula(resultado['formula_correta'])
        print(f"Normalizada 1: {f1_norm}")
        print(f"Normalizada 2: {f2_norm}")
        
        # Mostra variáveis
        vars1 = set(re.findall(r'[A-Z]', f1_norm))
        vars2 = set(re.findall(r'[A-Z]', f2_norm))
        print(f"Variáveis na 1ª: {sorted(vars1)}")
        print(f"Variáveis na 2ª: {sorted(vars2)}")
        print(f"Variáveis iguais: {vars1 == vars2}")
    
    def obter_decisao_usuario(self, resultado, numero, total):
        """
        Obtém a decisão do usuário sobre a fórmula
        """
        print(f"\n{'='*80}")
        print(f"🔍 REVISÃO MANUAL #{numero}/{total}")
        print("="*80)
        
        self.mostrar_formula_detalhada(resultado, numero)
        
        # Pergunta se quer alterar a classificação
        classificacao_atual = "EQUIVALENTE" if resultado['equivalente'] else "NÃO EQUIVALENTE"
        print(f"\nClassificação atual: {classificacao_atual}")
        
        while True:
            print("\nOpções:")
            print("  [1] Manter como EQUIVALENTE")
            print("  [2] Manter como NÃO EQUIVALENTE")
            print("  [3] Mudar para EQUIVALENTE (se estiver como NÃO)")
            print("  [4] Mudar para NÃO EQUIVALENTE (se estiver como EQUIVALENTE)")
            print("  [5] Ver mais detalhes")
            print("  [6] Pular para próxima")
            print("  [7] Sair da revisão")
            
            opcao = input("\nEscolha uma opção (1-7): ").strip()
            
            if opcao == "1":
                resultado['decisao_usuario'] = True
                resultado['equivalente'] = True
                print("\n✅ Classificado como EQUIVALENTE")
                return True
            elif opcao == "2":
                resultado['decisao_usuario'] = False
                resultado['equivalente'] = False
                print("\n❌ Classificado como NÃO EQUIVALENTE")
                return True
            elif opcao == "3":
                if not resultado['equivalente']:
                    resultado['decisao_usuario'] = True
                    resultado['equivalente'] = True
                    print("\n✅ Classificação alterada para EQUIVALENTE")
                    return True
                else:
                    print("\n⚠️  Já está classificado como EQUIVALENTE")
            elif opcao == "4":
                if resultado['equivalente']:
                    resultado['decisao_usuario'] = False
                    resultado['equivalente'] = False
                    print("\n❌ Classificação alterada para NÃO EQUIVALENTE")
                    return True
                else:
                    print("\n⚠️  Já está classificado como NÃO EQUIVALENTE")
            elif opcao == "5":
                # Mostra mais detalhes
                print("\n" + "="*80)
                print("🔍 DETALHES ADICIONAIS")
                print("="*80)
                print(f"Texto completo: {resultado['texto_original']}")
                print(f"Similaridade: {resultado['similaridade']:.2%}")
                print(f"Similaridade > 0.8: {'SIM' if resultado['similaridade'] > 0.8 else 'NÃO'}")
                print(f"Variáveis iguais: {'SIM' if set(re.findall(r'[A-Z]', self.normalizar_formula(resultado['formula_errada']))) == set(re.findall(r'[A-Z]', self.normalizar_formula(resultado['formula_correta']))) else 'NÃO'}")
                continue
            elif opcao == "6":
                print("\n⏭️  Pulando para próxima fórmula...")
                return False
            elif opcao == "7":
                print("\n🛑 Saindo da revisão...")
                return False
            else:
                print("\n❌ Opção inválida. Tente novamente.")
    
    def revisar_manualmente(self, resultados):
        """
        Permite revisão manual de todas as fórmulas
        """
        if not resultados:
            print("Nenhum resultado para revisar.")
            return resultados
        
        print("\n" + "="*80)
        print("🔍 INICIANDO REVISÃO MANUAL")
        print("="*80)
        print(f"Total de fórmulas a revisar: {len(resultados)}")
        print("Você poderá mudar a classificação de cada fórmula manualmente.\n")
        
        # Pergunta se quer revisar todas ou apenas as não equivalentes
        print("Opções de revisão:")
        print("  [1] Revisar TODAS as fórmulas")
        print("  [2] Revisar apenas NÃO EQUIVALENTES")
        print("  [3] Revisar apenas EQUIVALENTES")
        
        opcao = input("\nEscolha uma opção (1-3): ").strip()
        
        if opcao == "2":
            resultados_filtrados = [r for r in resultados if not r['equivalente']]
            print(f"\n🔍 Revisando {len(resultados_filtrados)} fórmulas NÃO EQUIVALENTES...")
        elif opcao == "3":
            resultados_filtrados = [r for r in resultados if r['equivalente']]
            print(f"\n🔍 Revisando {len(resultados_filtrados)} fórmulas EQUIVALENTES...")
        else:
            resultados_filtrados = resultados
            print(f"\n🔍 Revisando TODAS as {len(resultados_filtrados)} fórmulas...")
        
        if not resultados_filtrados:
            print("Nenhuma fórmula para revisar.")
            return resultados
        
        for i, resultado in enumerate(resultados_filtrados, 1):
            # Encontra o índice original para atualizar
            idx_original = resultados.index(resultado)
            
            # Mostra e obtém decisão
            continuar = self.obter_decisao_usuario(resultado, i, len(resultados_filtrados))
            
            if not continuar:
                print("\n🛑 Revisão interrompida pelo usuário.")
                break
            
            # Atualiza o resultado original
            resultados[idx_original] = resultado
        
        # Conta as mudanças
        mudancas = sum(1 for r in resultados if r['decisao_usuario'] is not None)
        print(f"\n📊 Revisão concluída! {mudancas} fórmulas foram revisadas manualmente.")
        
        return resultados
    
    def mostrar_relatorio_detalhado(self, resultados):
        """
        Mostra relatório detalhado com todas as fórmulas
        """
        if not resultados:
            print("Nenhum resultado para mostrar.")
            return
        
        total = len(resultados)
        equivalentes = [r for r in resultados if r['equivalente']]
        nao_equivalentes = [r for r in resultados if not r['equivalente']]
        revisados = [r for r in resultados if r['decisao_usuario'] is not None]
        
        print("\n" + "="*80)
        print("📊 RELATÓRIO DETALHADO DE ANÁLISE")
        print("="*80)
        print(f"Total de registros analisados: {total}")
        print(f"✅ Fórmulas equivalentes: {len(equivalentes)} ({len(equivalentes)/total*100:.1f}%)")
        print(f"❌ Fórmulas não equivalentes: {len(nao_equivalentes)} ({len(nao_equivalentes)/total*100:.1f}%)")
        print(f"👤 Fórmulas revisadas manualmente: {len(revisados)}")
        
        # Mostra fórmulas equivalentes
        if equivalentes:
            print("\n" + "="*80)
            print("✅ FÓRMULAS EQUIVALENTES (Serão atualizadas)")
            print("="*80)
            for i, r in enumerate(equivalentes, 1):
                revisado = "👤" if r['decisao_usuario'] is not None else "🤖"
                print(f"\n{i}. {revisado} Linha {r['linha']} - Similaridade: {r['similaridade']:.2%}")
                print(f"   Errada: {r['formula_errada']}")
                print(f"   Correta: {r['formula_correta']}")
        
        # Mostra fórmulas não equivalentes
        if nao_equivalentes:
            print("\n" + "="*80)
            print("❌ FÓRMULAS NÃO EQUIVALENTES (Não serão atualizadas)")
            print("="*80)
            for i, r in enumerate(nao_equivalentes, 1):
                revisado = "👤" if r['decisao_usuario'] is not None else "🤖"
                print(f"\n{i}. {revisado} Linha {r['linha']} - Similaridade: {r['similaridade']:.2%}")
                print(f"   Errada: {r['formula_errada']}")
                print(f"   Correta: {r['formula_correta']}")
    
    def perguntar_atualizacao(self, resultados):
        """
        Pergunta ao usuário se deseja atualizar
        """
        if not resultados:
            return False
        
        equivalentes = [r for r in resultados if r['equivalente']]
        if not equivalentes:
            print("\nℹ️  Nenhuma fórmula equivalente encontrada para atualizar.")
            return False
        
        print("\n" + "="*80)
        print("⚠️  CONFIRMAÇÃO DE ATUALIZAÇÃO")
        print("="*80)
        print(f"Serão atualizadas {len(equivalentes)} fórmulas neste arquivo.")
        
        # Mostra resumo do que será atualizado
        print("\nResumo das atualizações:")
        for i, r in enumerate(equivalentes[:5], 1):
            print(f"  {i}. {r['formula_errada']} -> {r['formula_correta']}")
        if len(equivalentes) > 5:
            print(f"  ... e mais {len(equivalentes) - 5} fórmulas")
        
        while True:
            resposta = input("\nDeseja atualizar este arquivo? (s/n): ").strip().lower()
            if resposta in ['s', 'sim', 'y', 'yes']:
                return True
            elif resposta in ['n', 'nao', 'não', 'no']:
                return False
            else:
                print("Resposta inválida. Digite 's' para sim ou 'n' para não.")
    
    def atualizar_verifications(self, resultados):
        """
        Atualiza as verifications que são equivalentes para a forma correta
        """
        if self.df is None or not resultados:
            print("Nenhum dado para atualizar.")
            return 0
        
        contador = 0
        for resultado in resultados:
            if resultado['equivalente']:
                idx = resultado['linha']
                texto_original = resultado['texto_original']
                formula_errada = resultado['formula_errada']
                formula_correta = resultado['formula_correta']
                
                # Atualiza o texto
                novo_texto = texto_original.replace(formula_errada, formula_correta)
                
                # Se o texto foi alterado, atualiza o DataFrame
                if novo_texto != texto_original:
                    self.df.at[idx, 'verification'] = novo_texto
                    contador += 1
        
        print(f"\n✅ {contador} registros atualizados com sucesso!")
        return contador
    
    def salvar_csv(self, nome_arquivo=None):
        """
        Salva o DataFrame atualizado em um novo arquivo CSV
        """
        if self.df is None:
            print("DataFrame vazio.")
            return None
        
        if nome_arquivo is None:
            base, ext = os.path.splitext(self.csv_path)
            nome_arquivo = f"{base}_ok{ext}"
        
        try:
            self.df.to_csv(nome_arquivo, index=False)
            print(f"✅ Arquivo salvo como: {nome_arquivo}")
            return nome_arquivo
        except Exception as e:
            print(f"❌ Erro ao salvar arquivo: {e}")
            return None
    
    def executar_analise_completa(self):
        """
        Executa a análise completa com interação do usuário
        """
        print(f"\n📁 Analisando: {self.csv_path}")
        print("-"*60)
        
        # Analisa as verifications
        resultados = self.analisar_verifications()
        
        if not resultados:
            print("ℹ️  Nenhuma fórmula encontrada para análise.")
            return None
        
        # Mostra relatório inicial
        self.mostrar_relatorio_detalhado(resultados)
        
        # Pergunta se quer fazer revisão manual
        print("\n" + "="*80)
        print("🔍 OPÇÕES DE REVISÃO")
        print("="*80)
        print("Você pode revisar manualmente as fórmulas e alterar a classificação.")
        
        while True:
            resposta = input("\nDeseja fazer revisão manual? (s/n): ").strip().lower()
            if resposta in ['s', 'sim', 'y', 'yes']:
                resultados = self.revisar_manualmente(resultados)
                break
            elif resposta in ['n', 'nao', 'não', 'no']:
                print("\n⏭️  Pulando revisão manual.")
                break
            else:
                print("Resposta inválida. Digite 's' para sim ou 'n' para não.")
        
        # Mostra relatório final após revisão
        self.mostrar_relatorio_detalhado(resultados)
        
        # Pergunta se deseja atualizar
        if self.perguntar_atualizacao(resultados):
            # Atualiza as fórmulas equivalentes
            atualizados = self.atualizar_verifications(resultados)
            
            if atualizados > 0:
                # Salva o arquivo atualizado
                arquivo_salvo = self.salvar_csv()
                return {
                    'atualizados': atualizados,
                    'arquivo_salvo': arquivo_salvo,
                    'resultados': resultados,
                    'revisados': sum(1 for r in resultados if r['decisao_usuario'] is not None)
                }
        else:
            print("\n⏭️  Atualização cancelada pelo usuário.")
            return {'atualizados': 0, 'arquivo_salvo': None, 'resultados': resultados}
        
        return None


# =============================================================================
# NOVAS FUNÇÕES PARA PROCESSAMENTO EM LOTE E VALIDAÇÃO ÚNICA
# =============================================================================

def coletar_ocorrencias(arquivos):
    """
    Analisa todos os arquivos e retorna lista de ocorrências.
    Cada ocorrência é um dicionário com:
        arquivo, linha, formula_errada, formula_correta,
        similaridade, texto_original, idx_original
    """
    ocorrencias = []
    for arquivo_info in arquivos:
        caminho = arquivo_info['caminho']
        analisador = FormulaAnalyzer(caminho)
        if analisador.df is not None:
            resultados = analisador.analisar_verifications()
            if resultados:
                for r in resultados:
                    # Coletamos apenas os considerados equivalentes (automático)
                    if r['equivalente']:
                        ocorrencias.append({
                            'arquivo': caminho,
                            'linha': r['linha'],
                            'formula_errada': r['formula_errada'],
                            'formula_correta': r['formula_correta'],
                            'similaridade': r['similaridade'],
                            'texto_original': r['texto_original'],
                            'idx_original': r['linha']  # para referência
                        })
    return ocorrencias


def agrupar_ocorrencias(ocorrencias):
    """
    Agrupa as ocorrências por par (formula_errada, formula_correta).
    Retorna um dicionário chave -> lista de ocorrências.
    """
    grupos = defaultdict(list)
    for occ in ocorrencias:
        chave = (occ['formula_errada'], occ['formula_correta'])
        grupos[chave].append(occ)
    return grupos


def validar_grupos(grupos):
    """
    Apresenta cada grupo para o usuário e retorna dicionário de decisões.
    Chave = (errada, correta), Valor = True/False.
    """
    decisoes = {}
    total = len(grupos)
    print(f"\n🔍 Validação única de substituições ({total} grupos distintos)\n")
    for i, (chave, lista) in enumerate(grupos.items(), 1):
        errada, correta = chave
        print("\n" + "="*80)
        print(f"Grupo {i}/{total} – {len(lista)} ocorrência(s)")
        print(f"Errada: {errada}")
        print(f"Correta: {correta}")
        # Mostra um exemplo do texto original
        exemplo = lista[0]['texto_original']
        print(f"Exemplo de texto original: {exemplo[:100]}...")
        print("\nEsta substituição deve ser aplicada?")
        resposta = input("(s/n): ").strip().lower()
        if resposta in ('s', 'sim', 'y', 'yes'):
            decisoes[chave] = True
        else:
            decisoes[chave] = False
    return decisoes
#Errada: (A->B)&(C->D), A|C, ~B |- ~A Correta: (A->B)&(C->D),A|C,~B|-C

def aplicar_atualizacoes_em_lote(ocorrencias, decisoes):
    """
    Aplica as atualizações em todos os arquivos, agrupando por arquivo para salvar uma vez.
    Cada ocorrência aprovada terá seu verification substituído por:
        f"A demonstração está correta. {formula_correta}"
    """
    # Agrupa ocorrências por arquivo
    por_arquivo = defaultdict(list)
    for occ in ocorrencias:
        por_arquivo[occ['arquivo']].append(occ)
    
    total_atualizados = 0
    for arquivo, lista_occ in por_arquivo.items():
        # Carrega o DataFrame
        analisador = FormulaAnalyzer(arquivo)
        if analisador.df is None:
            continue
        df = analisador.df
        alterado = False
        for occ in lista_occ:
            chave = (occ['formula_errada'], occ['formula_correta'])
            if decisoes.get(chave, False):
                linha = occ['linha']
                # Substitui todo o texto pelo novo padrão
                novo_texto = f"A demonstração está correta. {occ['formula_correta']}"
                df.at[linha, 'verification'] = novo_texto
                alterado = True
                total_atualizados += 1
        if alterado:
            # Salva com sufixo _atualizado
            base, ext = os.path.splitext(arquivo)
            novo_nome = f"{base}ok_{ext}"
            df.to_csv(novo_nome, index=False)
            print(f"✅ Arquivo atualizado: {novo_nome}")
        else:
            print(f"ℹ️ Nenhuma alteração em {arquivo}")
    print(f"\n✅ Total de registros atualizados em todos os arquivos: {total_atualizados}")


def processar_todos_com_validacao_unica():
    """
    Função principal para o novo fluxo: coleta, agrupa, valida uma vez, aplica em lote.
    """
    # Configurações (copiadas do main original)
    MODELS = [
        "phi-4",
        "gpt-oss-20b",
        "mistral-small-3.2-24b-instruct-2506",
        "qwen3-32b",
        "gpt-oss-120b",
        "qwen3.5-35b-a3b", 
        "google_gemma-4-26b-a4b"
    ]
    
    BASE_PATH = "/home/luana/Documentos/FinalResults-main/organizando/dn_experiments_results"
    
    FILE_PATTERNS = {
        "S0": "{model}/{tipo}/zero_simples/results_zero_simples_{model}_{tipo}.csv",
        "S1": "{model}/{tipo}/few1_simples/results_few1_simples_{model}_{tipo}.csv",
        "S2": "{model}/{tipo}/few2_simples/results_few2_simples_{model}_{tipo}.csv",
        "S3": "{model}/{tipo}/few3_simples/results_few3_simples_{model}_{tipo}.csv",
        "S5": "{model}/{tipo}/few_simples/results_few_simples_{model}_{tipo}.csv",
        "C0": "{model}/{tipo}/zero_completo/results_zero_completo_{model}_{tipo}.csv",
        "C1": "{model}/{tipo}/few1_completo/results_few1_completo_{model}_{tipo}.csv",
        "C2": "{model}/{tipo}/few2_completo/results_few2_completo_{model}_{tipo}.csv",
        "C3": "{model}/{tipo}/few3_completo/results_few3_completo_{model}_{tipo}.csv",
        "C5": "{model}/{tipo}/few_completo/results_few_completo_{model}_{tipo}.csv",
    }
    
    TIPOS = ["PRO", "PRE"]
    
    # Verifica se o diretório base existe
    if not os.path.exists(BASE_PATH):
        print(f"❌ Diretório base não encontrado: {BASE_PATH}")
        # Tenta encontrar caminho alternativo
        caminho_alternativo = input("Digite o caminho alternativo (ou pressione Enter para usar o atual): ").strip()
        if caminho_alternativo:
            BASE_PATH = caminho_alternativo
        else:
            print("❌ Não foi possível encontrar o diretório.")
            return
    
    print(f"\n📁 Diretório base: {BASE_PATH}")
    
    # Encontra todos os arquivos
    arquivos = []
    for model in MODELS:
        for tipo in TIPOS:
            for key, pattern in FILE_PATTERNS.items():
                caminho = pattern.format(model=model, tipo=tipo)
                caminho_completo = os.path.join(BASE_PATH, caminho)
                if os.path.exists(caminho_completo):
                    arquivos.append({
                        'model': model,
                        'tipo': tipo,
                        'padrao': key,
                        'caminho': caminho_completo
                    })
    
    if not arquivos:
        print("❌ Nenhum arquivo encontrado!")
        return
    
    print(f"\n✅ Encontrados {len(arquivos)} arquivos.")
    
    # 1. Coletar ocorrências em todos os arquivos
    print("\n🔍 Coletando ocorrências em todos os arquivos...")
    ocorrencias = coletar_ocorrencias(arquivos)
    if not ocorrencias:
        print("Nenhuma substituição equivalente encontrada.")
        return
    
    print(f"Total de ocorrências: {len(ocorrencias)}")
    
    # 2. Agrupar por par (errada, correta)
    grupos = agrupar_ocorrencias(ocorrencias)
    print(f"Grupos distintos: {len(grupos)}")
    
    # 3. Validar cada grupo uma única vez
    decisoes = validar_grupos(grupos)
    
    # 4. Aplicar as atualizações em todos os arquivos
    aplicar_atualizacoes_em_lote(ocorrencias, decisoes)


# =============================================================================
# FUNÇÃO MAIN ORIGINAL (adaptada para oferecer a nova opção)
# =============================================================================

def processar_arquivo_especifico(caminho_arquivo):
    """
    Processa um arquivo específico com interação (modo antigo).
    """
    if not os.path.exists(caminho_arquivo):
        print(f"❌ Arquivo não encontrado: {caminho_arquivo}")
        return
    
    print(f"✅ Arquivo encontrado: {caminho_arquivo}")
    
    # Cria o analisador
    analisador = FormulaAnalyzer(caminho_arquivo)
    
    if analisador.df is not None:
        # Exibe as colunas do DataFrame
        print(f"\n📋 Colunas do DataFrame: {list(analisador.df.columns)}")
        
        # Executa a análise completa
        resultado = analisador.executar_analise_completa()
        
        if resultado:
            if resultado.get('atualizados', 0) > 0:
                print(f"\n✅ Análise concluída! {resultado['atualizados']} registros atualizados.")
                revisados = resultado.get('revisados', 0)
                if revisados > 0:
                    print(f"👤 {revisados} fórmulas foram revisadas manualmente.")
                if resultado.get('arquivo_salvo'):
                    print(f"📁 Arquivo salvo em: {resultado['arquivo_salvo']}")
            else:
                print("\nℹ️  Nenhuma atualização foi realizada.")


def main():
    """
    Função principal com menu de opções.
    """
    # Verifica se foi passado um arquivo específico como argumento
    if len(sys.argv) > 1:
        caminho = sys.argv[1]
        if os.path.exists(caminho):
            processar_arquivo_especifico(caminho)
        else:
            print(f"❌ Arquivo não encontrado: {caminho}")
        return
    
    # Menu interativo
    print("\n" + "="*80)
    print("🔧 FERRAMENTA DE ATUALIZAÇÃO DE FÓRMULAS")
    print("="*80)
    print("Opções:")
    print("  1. Processar um arquivo específico (modo antigo, com revisão por ocorrência)")
    print("  2. Processar TODOS os arquivos com validação única (novo modo)")
    print("  3. Sair")
    
    opcao = input("\nEscolha uma opção (1-3): ").strip()
    
    if opcao == "1":
        caminho_arquivo = input("Digite o caminho completo do arquivo CSV: ").strip()
        processar_arquivo_especifico(caminho_arquivo)
    elif opcao == "2":
        processar_todos_com_validacao_unica()
    elif opcao == "3":
        print("Saindo...")
    else:
        print("Opção inválida.")

if __name__ == "__main__":
    main()
