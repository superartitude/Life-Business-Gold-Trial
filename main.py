'''
Uma continuação do Life Business Gold Trial, agora sendo Life Business Gold Trial 2 -- Bem inovador...
IDEIAS PARA NÃO SE PERDER NO MEIO:
Terá algumas das funcionalidades do primeiro jogo, MAS SEM OS TRABALHOS DE CONTAS, para ser mais divertido
O jogador terá que lidar com o bem estar de SEU personagem (roupa, alimentação e POSSIVELMENTE sistema de status)
Vê se Vale a pena ter o sistema online do primeiro jogo (ranking e doação de dinheiro/ Leilão de investimentos)
Não terá END-GAME (Diferente do primeiro jogo, que era comprar o globo terrestre)
OBRIGATÓRIO: ter a criptografia própria como no primeiro jogo - e organizar de maneira melhor aonde irá ficar os saves json
OPCIONAL: Uma IA aconselhadora, *sem ser o rofolfo pelo OLLAMA que é burro.
'''

# CORES PARA TEXTO:
VERDE = '\033[32m'
AMARELO = '\033[33m'
AZUL = '\033[34m'
VERMELHO = '\033[31m'
RESET = '\033[0m'

#IMPORTS E DEFS PRIMÁRIOS

#-IMPORTS
import copy
import os,json,sys
from time import sleep,time
from random import choice,randint,uniform,choices,random,sample
import threading
from save import carregar_dados,DEScodificar,salvar_dados,registrar_jogador
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
from pygame import mixer
from pathlib import Path
from online import *

#--DEFS DINÃMICA DE HUD

def digitar(texto, velocidade=0.05):
    for caractere in texto:
        sys.stdout.write(caractere)
        sys.stdout.flush()
        sleep(velocidade)
    print()


def limpar(): #o os.sla oque
    os.system('cls' if os.name == 'nt' else 'clear')


#INICIANDO SISTEMA DE SOM:
mixer.init()
limpar()

BASE_DIR = Path(sys.executable).resolve().parent if (getattr(sys, "frozen", False) or "__compiled__" in globals()) else Path(__file__).resolve().parent
PASTA_SONS = BASE_DIR / "sons"


def tocar_som(nome_arquivo, volume=1, loop=1):
    arquivo = next(PASTA_SONS.rglob(nome_arquivo), None)
    
    if arquivo:
        som = mixer.Sound(str(arquivo))
        som.set_volume(volume)
        repeticoes = -1 if loop == -1 else max(0, loop - 1)
        som.play(loops=repeticoes)
        return som
    else:
        print(f"Aviso: Áudio '{nome_arquivo}' não encontrado em {PASTA_SONS}")
        return None

# MEUS DEFS DIVERSOS PARA EVITAR REPETIÇÃO DE CÓDIGO EM hud/funcionamento:
def obter_titulo_social(metodo=None):
    if metodo ==None:
        nivel = jogador.status
    else:
        nivel = metodo
    
    if nivel <= 15:
        return f"{VERMELHO}Maltrapilho Invisível{RESET}"
    elif nivel <= 50:
        return f"{VERMELHO}Mendigo Esforçado{RESET}"
    elif nivel <= 150:
        return f"{AMARELO}Cidadão Comum{RESET}"
    elif nivel <= 400:
        return f"{AZUL}Trabalhador Alinhado{RESET}"
    elif nivel <= 800:
        return f"{AZUL}Estilo de Luxo do Bairro{RESET}"
    elif nivel <= 1500:
        return f"{VERDE}Empresário de Respeito{RESET}"
    elif nivel <= 3000:
        return f"{VERDE}Magnata Elegante{RESET}"
    elif nivel <= 5000:
        return f"{AMARELO}Soberano do Capitalismo{RESET}"
    else:
        return f"{AZUL}LENDA {VERMELHO}VINTAGE {VERDE}MUNDIAL{RESET}"
def centralizando_colorido(COR=RESET, frase_centro='DEBUG: ESQUECEU DE POR A FRASE', caracter='=', dist=70):
    qtd_cores = frase_centro.count('\033')
    ajuste = qtd_cores * len(COR)
    
    print(COR, end='')
    print(frase_centro.center(dist + ajuste, caracter), flush=True)
    print(RESET, end='')
def barrar_divida():
    if jogador.banco < 0:
        print(f'{VERMELHO}PAGUE SUA DÍVIDA PRIMEIRO!{RESET}')
        sleep(3)
        return '!'
    else:
        return 'p'
def enviar_not(mensagem):
    if 'Telefone' in jogador.inventario:
        jogador.notifi.append(mensagem)
        jogador.viu_notifi = False
        if jogador.som_not:
            tocar_som('notificacao.mp3')
        salvar_dados('jogador')
def linha_caracter(caracter='-',cor = RESET,vezes=70):
    print(f"{cor}{vezes * caracter}{RESET}", flush=True)
def tradutor_quantia(numero_str):
    numero_str = numero_str.upper().strip()
    
    # Dicionário mapeando cada letra ao seu multiplicador
    multiplicadores = {
        'K': 1_000,
        'M': 1_000_000,
        'B': 1_000_000_000,
        'T': 1_000_000_000_000,
        'Q': 1_000_000_000_000_000
    }
    
    # Pega o último caractere
    ultima_letra = numero_str[-1]
    
    # Se a última letra estiver no nosso dicionário
    if ultima_letra in multiplicadores:
        # Pega tudo menos a última letra e converte para inteiro
        numero_int = float(numero_str[:-1])
        return numero_int * multiplicadores[ultima_letra]
    
    # Se não tiver letra, tenta converter o texto inteiro diretamente
    return float(numero_str)
def gerar_investidor():
    nomes = ['Rodolfo','Amélia','Jorge','Muzart','Tadeu','Marcos','Ali','Grabriel','Paulo','Maria','Júlia','Ana','Lara']
    sobrenomes = ["Almeida", "Oliveira", "Nogueira", "Tupinambá", "Takahashi", "Kowalski", "Diallo", "Benítez", "Lindqvist", "Haddad", "O'Connor", "Chatterjee", "Moretti"]
    sobrenomes_finais = ["Santos", "Filho", "Neto", "Júnior", "Sobrinho", "Terceiro", "Conceição", "Assunção", "Nascimento", "Cruz", "Matias", "Reyes", "González"]


    jogador_areas = copy.deepcopy(negocios['reconhecimento_empresas'])

    a = randint(1,4)
    if a < 3:
        nome_gerado = f'{choice(nomes)} {choice(sobrenomes)}'
    else:
        nome_gerado = f'{choice(nomes)} {choice(sobrenomes)} {choice(sobrenomes_finais)}'

    areas = [nome for nome in negocios['possui_empresas'].keys()]
    area_escolhida = choice(areas)
    
    medidor = jogador_areas[area_escolhida]
    if medidor > 0:
        if medidor < 350:
            patrimonio = randint(300_000, 1_000_000)
            classe = 'B'
            exigencia = randint(50, 250)       # Exige pelo menos um Smoking básico + alguns acessórios
        elif medidor < 600:
            patrimonio = randint(1_000_000, 10_000_000)
            classe = 'A'
            exigencia = randint(300, 800)      # Pede Smoking Platina Premium ou bons acessórios
        elif medidor < 800:
            patrimonio = randint(10_000_000, 50_000_000)
            classe = 'S'
            exigencia = randint(900, 1800)     # Exige roupa top + Anel de diamante / Luva
        else:
            patrimonio = randint(50_000_000, 3_500_000_000)
            classe = 'Z'
            exigencia = randint(2000, 2900)
    else:
        medidor = 0
        classe = 'Nan'
        exigencia = 0
        patrimonio = 0

    investidor = {
        'nome': nome_gerado,
        'patrimonio': patrimonio,
        'rank': classe,
        'area':area_escolhida,
        'exigencia':exigencia,
        'fama': medidor}
    
    return investidor

# PADRONIZANDO PERSONAGEM DO USUARIO:

from defaults import user_padrão, save_negocios_default

#DICA SUPER IMPORTANTE, AO ADICIONAR NOVA EMPRESA, DEVE MEXER NOS SEGUINTES DEFS: main_neocios, e criar o minigame/método de compra. E na parte de festas, para adicionar um codinome_areas para o nome  da empresa



# PADRONIZANDO PERSONAGEM DO USUARIO.

user_final = carregar_dados('jogador',user_padrão)
codigo_money = DEScodificar('S:Q_PQA_NINER_BARE_TENçI_BRR_BARY_ANDA_NINEN_MINUS')

# CLASSE PARA PERSONAGEM DO USUARIO PADRÃO/SAVE
class user:
    def __init__(self, dict_user):
        try:
            self.nome = dict_user['nome']
            self.roupa = dict_user['roupa']
            self.fome = dict_user['fome']
            self.guarda_roupa = dict_user['guarda_roupa']
            self.guarda_acessorio = dict_user['guarda_acessorio']
            self.inventario = dict_user['inventario']
            self.status = dict_user['status']
            self.carteira = dict_user['carteira']
            self.banco = dict_user['banco']
            self.licenças = dict_user['licenças']
            self.notifi = dict_user.get('notifi', dict_user['not_cel'])
            self.viu_notifi = dict_user.get('viu_notifi', dict_user['viu_cel'])
            self.cnpj = dict_user['cnpj']
            self.creditos = dict_user['creditos']
            self.radar = dict_user['radar']
            self.tempo_radar = dict_user['tempo_radar']
            self.som_not = dict_user['som_not']
            self.nome_som = dict_user['nome_som']
            self.arquivo_som = dict_user['arquivo_som']
            self.tem_cofre = dict_user['tem_cofre']
            self.cofre = dict_user['cofre']
            self.bobao = dict_user['bobao']
            self.BANIDO = dict_user['BANIDO']
            self.forcar_nuvem = False
            self.prefere = dict_user['prefere']
        except (ValueError, TypeError, KeyError):
            self.nome = user_padrão['nome']
            self.roupa = user_padrão['roupa']
            self.guarda_roupa = user_padrão['guarda_roupa']
            self.guarda_acessorio = user_padrão['guarda_acessorio']
            self.fome = user_padrão['fome']
            self.inventario = user_padrão['inventario']
            self.status = user_padrão['status']
            self.carteira = user_padrão['carteira']
            self.banco = user_padrão['banco']
            self.licenças = user_padrão['licenças']
            self.notifi = user_padrão.get('notifi', user_padrão['not_cel'])
            self.viu_notifi = user_padrão.get('viu_notifi', user_padrão['viu_cel'])
            self.cnpj = user_padrão['cnpj']
            self.creditos = user_padrão['creditos']
            self.radar = user_padrão['radar']
            self.tempo_radar = user_padrão['tempo_radar']
            self.som_not = user_padrão['som_not']
            self.nome_som = user_padrão['nome_som']
            self.arquivo_som = user_padrão['arquivo_som']
            self.tem_cofre = user_padrão['tem_cofre']
            self.cofre = user_padrão['cofre']
            self.bobao = user_padrão['bobao']
            self.BANIDO = user_padrão['BANIDO']
            self.forcar_nuvem = False
            self.prefere = user_padrão['prefere']


#METODO PARA EVITAR CONFLITOS DE VERSÃO ANTIGA COM NOVA:
try:
    for chave,valor in user_padrão.items():

        if chave not in user_final:
            user_final[chave] = valor
except TypeError:
    jogador = user(user_padrão)
    registrar_jogador(jogador)
    registrar_jogador_online(jogador)
    print(f'{VERMELHO} A não! {RESET}'.center(168,'='),flush=True)
    print('SEU ARQUIVO CORROMPEU, será NECESSÁRIO APAGAR o arquivo "jogador.json" para continuar com seu nome escolhido. Infelizmente seu progresso foi perdido. - Rogerin'.center(120,' '))
    print()
    input('[ENTER PARA CONTINUAR]'.center(160,' '))



negocios = carregar_dados('empresa',save_negocios_default)

for chave, sub_dicionario in save_negocios_default.items():
    if chave not in negocios:
        # Se o negócio nem existir, copia ele inteiro por segurança
        import copy
        negocios[chave] = copy.deepcopy(sub_dicionario)
    else:
        # Se o negócio existe, verifica cada configuração interna dele
        if isinstance(sub_dicionario, dict):
            for sub_chave, sub_valor in sub_dicionario.items():
                if sub_chave not in negocios[chave]:
                    negocios[chave][sub_chave] = sub_valor

jogador = user(user_final)
registrar_jogador(jogador)
registrar_jogador_online(jogador)

if not os.path.exists('jogador.json'): #CASO NÃO EXISTA SAVE
    inicio = True
    
    from intro import intro,logo
    intro()
    sleep(5)
    while inicio:
        limpar()
        print(logo)
        linha_caracter(AZUL)
        jogador.nome = input('Qual seu nome?\n>>> ').strip()
        if len(jogador.nome) < 2:
            print(f'{VERMELHO}Digite um nome com pelo menos 2 caracteres!{RESET}')
            sleep(2)
            continue
        if nome_ja_existe(jogador.nome):
            print(f'{VERMELHO}Esse nome já está em uso por outro jogador! Escolha outro.{RESET}')
            sleep(2)
            continue
        confirmar = input(f'Confirmar seu nome como "{jogador.nome}"?\n[S/N]: ').strip().upper()
        if confirmar == 'S':
            salvar_dados('jogador')
            inicio = False
            break
else:
    from intro import logo
    digitar(logo,velocidade=0.0009)
    sleep(3)

#DEFS PARA TRHEADS E SUAS GLOBAIS FICARÃO DAQUI PARA BAIXO:
passou_fome = False
ultimo_rendimento = 'N/A'
lista_contratos_petrol = []

def fome():
    global passou_fome
    while True:
        sleep(45)
        if not passou_fome:
            if jogador.fome > 0:
                jogador.fome -= 1
            else:
                passou_fome = True
def menu_hospital():
    global passou_fome
    centralizando_colorido(AZUL,'HOSPITAL','+')
    print(f'{VERMELHO}Você desmaiou por falta de alimento!\nA multa do hospital fica em $3,000.00',flush=True)
    levar_multa(3000)
    jogador.fome = 100
    salvar_dados('jogador')
    input('\n-----------------------[ENTER PARA SAIR DO HOSPITAL]-----------------------')
    passou_fome = False
def miner_gpu():
    moedas_dados = {
        'BITINHOS COINS': {'dificuldade': 700000, 'chance_base': 5},
        'LIBRHETER': {'dificuldade': 4000, 'chance_base': 15},
        'CROUCH COIN': {'dificuldade': 1200, 'chance_base': 30},
        'K.O C.O.I.N': {'dificuldade': 800, 'chance_base': 45},
        'TRASH COIN': {'dificuldade': 5, 'chance_base': 75},
        'BOBO COIN': {'dificuldade': 1, 'chance_base': 100}
    }
    while True:
        tempo_espera = 15
        
        if os.path.exists('hardware.json'):
            dados_hw = carregar_dados('hardware', [])
            
            if isinstance(dados_hw, dict) and 'gpus' in dados_hw:
                poder_total = 0
                for item_gpu in dados_hw['gpus']:
                    nome_da_placa = list(item_gpu.keys())[0]
                    poder_total += item_gpu[nome_da_placa]['poder_grafico']
                
                if poder_total > 0:
                    tempo_espera = max(2, 15 - (poder_total // 10))
                    
                    if 'moedas' not in dados_hw or not isinstance(dados_hw['moedas'], dict):
                        dados_hw['moedas'] = {}
                    
                    # Sistema de Sorte: Adiciona o bônus de poder para achar moedas raras
                    bonus_sorte = poder_total // 5
                    sorteio_rodada = uniform(0, 100) - bonus_sorte
                    
                    # Filtra quais moedas o jogador conseguiu a sorte de minerar nesse ciclo
                    moedas_disponiveis = []
                    for m, info in moedas_dados.items():
                        if sorteio_rodada <= info['chance_base']:
                            moedas_disponiveis.append(m)
                    
                    if not moedas_disponiveis:
                        moedas_disponiveis = ['BOBO COIN']
                    
                    # Escolhe uma moeda sorteada para focar o bloco minerado
                    moeda_sorteada = choice(moedas_disponiveis)
                    info_moeda = moedas_dados[moeda_sorteada]
                    
                    # Calcula a fração com um multiplicador aleatório de eficiência da rig
                    fator_eficiencia = uniform(0.8, 1.4)
                    fracao_ganha = (poder_total * fator_eficiencia) / (info_moeda['dificuldade'] * 100)
                    
                    # Garante que todas as chaves existam no JSON para não quebrar a tela
                    for m in moedas_dados.keys():
                        if m not in dados_hw['moedas']:
                            dados_hw['moedas'][m] = {'valor': 0.0, 'quantidade': 0.0}
                    
                    # Injeta a fração ganha apenas na moeda que foi sorteada no ciclo
                    dados_hw['moedas'][moeda_sorteada]['valor'] += fracao_ganha
                    
                    salvar_dados('hardware', dados_hw)
                else:
                    sleep(5)
        
        sleep(tempo_espera)
def banco_render_imposto():
    global ultimo_rendimento
    taxa_vez = 0
    while True:
        if jogador.banco > 25_000:
            sleep(25)
            if taxa_vez < 5:
                if jogador.banco >= 100_000_000:
                    valor = jogador.banco * 0.22
                    jogador.banco += jogador.banco * 0.22
                elif jogador.banco >= 1_500_000:
                    valor = jogador.banco * 0.12
                    jogador.banco += jogador.banco * 0.12
                elif jogador.banco >= 1_000_000:
                    valor = jogador.banco * 0.1
                    jogador.banco += jogador.banco * 0.1
                elif jogador.banco >= 500_000:
                    valor = jogador.banco * 0.08
                    jogador.banco += jogador.banco * 0.08
                elif jogador.banco >= 300_000:
                    valor = jogador.banco * 0.05
                    jogador.banco += jogador.banco * 0.05
                else:
                    valor = jogador.banco * 0.03
                    jogador.banco += jogador.banco * 0.03
                taxa_vez += 1
                ultimo_rendimento = valor
            else:
                if jogador.banco >= 100_000_000:
                    valor = jogador.banco * 0.15
                elif jogador.banco >= 1_500_000:
                    valor = jogador.banco * 0.11
                elif jogador.banco >= 1_000_000:
                    valor = jogador.banco * 0.10
                elif jogador.banco >= 500_000:
                    valor = jogador.banco * 0.08
                elif jogador.banco >= 300_000:
                    valor = jogador.banco * 0.05
                else:
                    valor = jogador.banco * 0.03

                if jogador.cnpj and any(negocios['possui_empresas'].values()):
                    valor *= 1.8

                jogador.banco = max(0, jogador.banco - valor)
                taxa_vez = 0

                if valor > 0:
                    logs.append(f'{VERMELHO}${valor:,.2f}/{AMARELO}IMPOSTO{RESET}')
                    enviar_not(f'{AMARELO}BANCO{RESET}: Foi cobrado o {VERMELHO}imposto{RESET} de ${valor:,.2f}.')

                salvar_dados('jogador')
        else:
            ultimo_rendimento = 'N/A'
            sleep(5)
def thread_producao_fazenda():
    # A lista de imprevistos pode ficar aqui no topo da função normalmente
    imprevistos_fazenda = [
        {
            'id': 'praga_gafanhoto',
            'nome_curto': 'Nuvem de Gafanhotos',
            'msg_celular': f'{VERMELHO}ALERTA AGRO{RESET}: Uma nuvem massiva de gafanhotos invadiu suas terras! Grande parte da plantação atual foi devorada antes da colheita.\nSerá necessário Escolher um alimento para plantar.',
            'perda_estoque': 0.80,
            'limpa_plantio': False
        },
        {
            'id': 'seca_severa',
            'nome_curto': 'Seca Extrema',
            'msg_celular': f'{VERMELHO}ALERTA CLIMA{RESET}: Ondas de calor extremo secaram o solo da sua fazenda. A produção do próximo ciclo foi severamente prejudicada.',
            'perda_estoque': 0.30,
            'limpa_plantio': False
        },
        {
            'id': 'geada_surpresa',
            'nome_curto': 'Geada de Inverno',
            'msg_celular': f'{VERMELHO}ALERTA CLIMA{RESET}: Uma geada surpresa congelou as plantações durante a madrugada. O estoque atual sofreu quebras nas vendas.',
            'perda_estoque': 0.50,
            'limpa_plantio': True
        },
        {
            'id': 'invasao_terra',
            'nome_curto': 'Invasão de Pragas Biológicas',
            'msg_celular': f'{VERMELHO}ALERTA SANITÁRIO{RESET}: Fungos e lagartas se espalharam pelo galpão principal. Parte dos alimentos estocados apodreceu.',
            'perda_estoque': 0.40,
            'limpa_plantio': False
        },
        {
            'id': 'incendio_trator',
            'nome_curto': 'Incêndio no Maquinário',
            'msg_celular': f'{VERMELHO}ALERTA SEGURANÇA{RESET}: Um curto-circuito causou um incêndio no galpão de tratores da fazenda. O susto paralisou os trabalhos.',
            'perda_estoque': 0.10,
            'limpa_plantio': False
        }
    ]
    alimentos = ['Trigo','Uva','Cevada','Algodão','Batata']
    TEMPO_GERAR_CONTA = 7
    global passou_fome
    while True:
        # Tempo de espera padrão a cada ciclo
         # Quanto maior o nível, menor o tempo (mínimo de 5 segundos)
        

        
        # 1. SEGURANÇA: Só roda se o arquivo existir
        if not os.path.exists('empresa.json'):
            sleep(15)
            continue
            
        # 2. SEGURANÇA: Só roda se o jogador de fato JÁ POSSUI a fazenda comprada
        if not negocios['possui_empresas']['Fazenda']:
            sleep(15)
            continue

        if passou_fome:
            sleep(30)
            continue

        if negocios['cont_contas'].count('Fazenda') == 3:
            sleep(15)
            continue

        
        fazenda_ref = negocios['Fazenda']
        plantado = negocios['Fazenda']['plantado_agora']
        nivel = fazenda_ref['nivel']
        tempo_espera = max(5, 18 - (nivel * 2))
        # Se não plantou nada ou o nível for 0 (proteção extra), pula o ciclo
        if plantado == 'Nenhum' or nivel == 0:
            sleep(10)
            continue
            
        # 1. VALOR FIXO POR UNIDADE
        precos_base = {
            'Trigo': 10.0,
            'Cevada': 15.0,
            'Uva': 30.0,
            'Batata': 12.0,
            'Algodão': 20.0
        }
        preco_unitario = precos_base.get(plantado, 10.0)
        
        # 2. QUANTIDADE BASE DE ACORDO COM O NÍVEL
        quantidade_base = nivel * 50
        
        # 3. IMPACTO DA ÉPOCA DE PLANTIO NA QUANTIDADE
        if plantado == fazenda_ref['epoca_plantio']:
            quantidade_final = int(quantidade_base * 2.5)
        else:
            quantidade_final = int(quantidade_base * 1)
            
        # 4. IMPACTO DA ÉPOCA DE MERCADO NO PREÇO
        if plantado == fazenda_ref['epoca_mercado']:
            preco_final = preco_unitario * 2.0
        else:
            preco_final = preco_unitario
            
        # Custo total desse lote colhido
        valor_lote = quantidade_final * preco_final
        
        # 5. SALVA NA LISTA NO FORMATO: { 'Alimento': valor_lote }
        novo_lote = {plantado: valor_lote}
        fazenda_ref['estoque_alimentos'].append(novo_lote)


        if negocios['Fazenda']['venda_automatica']:
            if len(fazenda_ref['estoque_alimentos']) >= negocios['Fazenda']['numero_para_venda']:
                ganho = 0
                estoque = negocios['Fazenda']['estoque_alimentos']
                for alimento_dict in estoque:
                    for nome_alimento, valor_lote in alimento_dict.items():
                        ganho += valor_lote
                negocios['Fazenda']['estoque_alimentos'] = []
                salvar_dados('empresa', negocios)
                receber_dinheiro(ganho)
                enviar_not(f'{AMARELO}FAZENDA{RESET}: A VENDA DOS ALIMENTOS TOTALIZOU EM {AMARELO}${ganho:,.2f}{RESET}')
                if negocios['reconhecimento_empresas']['Fazenda'] < 1000:
                    negocios['reconhecimento_empresas']['Fazenda'] += randint(0,7)
                    if negocios['reconhecimento_empresas']['Fazenda'] > 1000:
                        negocios['reconhecimento_empresas']['Fazenda'] = 1000
                salvar_dados('jogador')

        #APLICAR CONTA#
        if TEMPO_GERAR_CONTA > 0:
            TEMPO_GERAR_CONTA -= 1
        else:
            divida = (nivel * 4500) * uniform(1.8,2.9)
            negocios['cont_contas'].append('Fazenda')
            idx = negocios['cont_contas'].count('Fazenda')
            negocios['valor_contas'][f'Nº{idx}| Fazenda'] = divida
            enviar_not(f'{AZUL}ADMINISTRAÇÃO{RESET}: Nova conta recebida | Nº{idx}| Fazenda |')
            TEMPO_GERAR_CONTA = 7
            if idx >= 3:
                enviar_not(f'{VERMELHO}Fazenda{RESET}: Seu limite de contas em atraso chegou.\nParando os trabalhos até pagar a dívida.')

        
        # 6. CHANCE DE ACIDENTE (5% de chance)
        if random() < 0.05:
            desastre = choice(imprevistos_fazenda)
            fazenda_ref['acidente'] = desastre['nome_curto']
            
            estoque_atual = fazenda_ref['estoque_alimentos']
            if estoque_atual:
                manter_porcentagem = 1.0 - desastre['perda_estoque']
                limite_corte = int(len(estoque_atual) * manter_porcentagem)
                fazenda_ref['estoque_alimentos'] = estoque_atual[:limite_corte]
                
            if desastre['limpa_plantio']:
                fazenda_ref['plantado_agora'] = 'Nenhum'
                
            enviar_not(desastre['msg_celular'])
        # 7. CHANCE DE MUDAR CULTIVO (12% de chance)
        elif random() < 0.12:
            favorito_cultivo = choice(alimentos)
            favorito_mercado = choice(alimentos)
            
            fazenda_ref['epoca_plantio'] = favorito_cultivo
            fazenda_ref['epoca_mercado'] = favorito_mercado

            enviar_not(f'{AZUL}ALERTA NO MERCADO{RESET}: Alimento mais procurado agora é {favorito_mercado}')
        # 8. SALVA O ARQUIVO NO FIM DO TURNO (Uma única chamada limpa por ciclo)
        salvar_dados('empresa', negocios)
        sleep(tempo_espera)
def thread_Transporte():
    # Valores padrão de reset quando não há adversidades ativas
    lucro_acidente_padrao = 1.0
    adicional_acidente_padrao = 0
    
    lucro_acidente = lucro_acidente_padrao
    adicional_acidente = adicional_acidente_padrao
    tempo_acidente = 0

    TEMPO_GERAR_CONTA = 7

    global passou_fome
    while True:
        # 1. SEGURANÇA: Só roda se o arquivo existir
        if not os.path.exists('empresa.json'):
            sleep(15)
            continue
            
        # 2. SEGURANÇA: Só roda se o jogador de fato JÁ POSSUI a Transportadora comprada
        if not negocios.get('possui_empresas', {}).get('Transportadora', False):
            sleep(15)
            continue

        if passou_fome:
            sleep(30)
            continue

        if negocios['cont_contas'].count('Trasnportadora') == 3:
            sleep(15)
            continue


        trasnporte_ref = negocios['Transportadora']
        seguro = trasnporte_ref['seguro']
        nivel = trasnporte_ref['nivel'] 
        rodada_seguro = trasnporte_ref['rodada_seguro']
        # Correção das F-Strings com aspas alternadas para evitar erros de sintaxe
        acidentes_trasnporte = [
            {
                'nome_curto': 'Batida na estrada',
                'msg_celular': f"{VERMELHO}TRANSPORTADORA INFO{RESET}: Um caminhão da frota sofreu um acidente e irá para manutenção.{chr(10) + 'Foi lhe cobrado o valor de $62.000,00 pela manutenção' if not seguro else ''}.",
                'C_perda': True,
                'C_perda_total': False,
                'lucro_ganho': False,
                'lucro_perda': False,
                'perda': 62_000,
                'ganho': 0
            },
            {
                'nome_curto': 'Aumento no Diesel',
                'msg_celular': f"{VERMELHO}TRANSPORTADORA INFO{RESET}: O preço do combustível subiu, haverá quedas no lucro por um tempo.",
                'C_perda': False,
                'C_perda_total': False,
                'lucro_ganho': False,
                'lucro_perda': True,
                'perda': 0.4,  # Reduz o multiplicador para 40% do lucro total
                'ganho': 0
            },
            {
                'nome_curto': 'Desastre na ponte',
                'msg_celular': f"{VERMELHO}TRANSPORTADORA INFO{RESET}: Um grande acidente aconteceu na ponte, um caminhão da frota caiu da ponte sem chances de resgate.{chr(10) + 'Foi lhe cobrado o valor de $25.000,00 pela multa' if not seguro else ''}.",
                'C_perda': False,
                'C_perda_total': True,
                'lucro_ganho': False,
                'lucro_perda': False,
                'perda': 25_000,
                'ganho': 0
            },
            {
                'nome_curto': 'Queda no Diesel',  # Corrigido o nome de 'Assalto à carga' para fazer sentido com o texto
                'msg_celular': f"{VERDE}TRANSPORTADORA INFO{RESET}: O preço do combustível abaixou, haverá aumentos no lucro por um tempo.",
                'C_perda': False,
                'C_perda_total': False,
                'lucro_ganho': True,
                'lucro_perda': False,
                'perda': 0,
                'ganho': 2.9  # Multiplica o lucro por 2.9
            },
            {
                'nome_curto': 'Contrato lucrativo',
                'msg_celular': f"{VERDE}TRANSPORTADORA INFO{RESET}: Fechamos uma nova parceria de grande porte e o faturamento vai subir.",
                'C_perda': False,
                'C_perda_total': False,
                'lucro_ganho': True,
                'lucro_perda': False,
                'perda': 0,
                'ganho': 170_000  # Adiciona valor fixo por caminhão
            }
        ]

        if nivel == 0 or trasnporte_ref['caminhoes'] == 0:
            sleep(10)
            continue
        
        # LVL MAX É 10:
        valor_entrega_base = 500
        valor_entrega = valor_entrega_base * nivel
        valor_ganho = 0
        tempo_espera_PrCa = 0.5
        espera = 0.1
        
        # Loop usando diretamente a referência mutável do dicionário
        for caminhao in range(trasnporte_ref['caminhoes']):
            valor_ganho += (valor_entrega * lucro_acidente) + adicional_acidente
            espera += tempo_espera_PrCa
            sleep(espera)
            
        enviar_not(f'{AZUL}Transportadora{RESET}: Entregas feitas, valor arrecadado foi de ${valor_ganho:,.2f}.')
        if negocios['reconhecimento_empresas']['Transportadora'] < 1000:
            negocios['reconhecimento_empresas']['Transportadora'] += randint(0,6)
            if negocios['reconhecimento_empresas']['Transportadora'] > 1000:
                negocios['reconhecimento_empresas']['Transportadora'] = 1000
        receber_dinheiro(valor_ganho)
        salvar_dados('jogador')
        salvar_dados('empresa', negocios)

        #APLICAR CONTA#
        if TEMPO_GERAR_CONTA > 0:
            TEMPO_GERAR_CONTA -= 1
        else:
            divida = (nivel * 10_000) * trasnporte_ref['caminhoes'] / 2
            negocios['cont_contas'].append('Trasnportadora')
            idx = negocios['cont_contas'].count('Trasnportadora')
            negocios['valor_contas'][f'Nº{idx}| Trasnportadora'] = divida
            enviar_not(f'{AZUL}ADMINISTRAÇÃO{RESET}: Nova conta recebida | Nº{idx}| Trasnportadora |')
            TEMPO_GERAR_CONTA = 7
            if idx >= 3:
                enviar_not(f'{VERMELHO}Transportadora{RESET}: Seu limite de contas em atraso chegou.\nParando os trabalhos até pagar a dívida.')



        # ADVERSIDADES-------------------------------------------------------------------------------------#
        if tempo_acidente == 0:
            # Reseta os modificadores de volta para o padrão quando o tempo expira
            lucro_acidente = lucro_acidente_padrao
            adicional_acidente = adicional_acidente_padrao
            trasnporte_ref['acidente'] = 'Nenhum'
            
            if random() < 0.15:
                acidente = choice(acidentes_trasnporte)
                trasnporte_ref['acidente'] = acidente['nome_curto']
                enviar_not(acidente['msg_celular'])
                
                if acidente['C_perda']:
                    if seguro:
                        trasnporte_ref['em_reparo'] += 1
                    else:
                        trasnporte_ref['caminhoes'] -= 1
                        trasnporte_ref['em_reparo'] += 1
                        levar_multa(acidente['perda'])
                        
                elif acidente['lucro_perda']:
                    lucro_acidente = acidente['perda']
                    
                elif acidente['C_perda_total']:
                    if seguro:
                        enviar_not(f'{AZUL}SEGURO: Devido a perda de um veículo, liberamos um novo para entrar na frota imediatamente.{RESET}')
                    else:
                        trasnporte_ref['caminhoes'] -= 1
                        levar_multa(acidente['perda'])
                        
                elif acidente['lucro_ganho']:
                    if 'combustível' in acidente['msg_celular']:
                        lucro_acidente = acidente['ganho']
                    else:
                        adicional_acidente = acidente['ganho']
                        
                tempo_acidente = 10
                salvar_dados('jogador')
                salvar_dados('empresa', negocios)
                
        elif tempo_acidente == 5 and seguro:
            # Seguro devolve os caminhões na metade do tempo
            trasnporte_ref['caminhoes'] += trasnporte_ref['em_reparo']
            trasnporte_ref['em_reparo'] = 0
            salvar_dados('empresa', negocios)
            tempo_acidente -= 1
        else:
            tempo_acidente -= 1
        
        
        if seguro:
            if rodada_seguro == 0:
                valor = randint(40000,60000)
                if jogador.banco > -30_000:
                    enviar_not(f'{VERMELHO}SEGURO{RESET}: Foi cobrado ${valor:,.2f} para pagar o seguro.')
                    levar_multa(valor)
                else:
                    enviar_not(f'{VERMELHO}SEGURO{RESET}: Sua conta Bancária está muito negativa... foi lhe cobrado uma multa de $8.000,00 e será efetuado o encerramento de seu plano no seguro.')
                    levar_multa(8_000)
                    negocios['Transportadora']['seguro'] = False
                negocios['Transportadora']['rodada_seguro'] = 5
                salvar_dados('jogador')
                salvar_dados('empresa', negocios)
            else:
                negocios['Transportadora']['rodada_seguro'] -= 1
                salvar_dados('empresa', negocios)
        sleep(4)
def thread_Petrolifera():

    eventos_petrolifera = [
    {
        'nome_curto': 'Vazamento no Oleoduto',
        'msg_celular': f"{VERMELHO}PETROLÍFERA{RESET}: Uma ruptura no duto principal causou vazamento de óleo cru! O IBAMA aplicou uma multa ambiental de $850.000,00.",
        'tipo': 'multa',
        'valor': 850_000
    },
    {
        'nome_curto': 'Incêndio nos Tanques',
        'msg_celular': f"{VERMELHO}PETROLÍFERA{RESET}: Um superaquecimento incendiou o setor de armazenamento. Metade dos barris em estoque foi destruída!",
        'tipo': 'perda_estoque',
        'porcentagem': 0.50
    },
    {
        'nome_curto': 'Quebra de Bomba Extratora',
        'msg_celular': f"{VERMELHO}PETROLÍFERA{RESET}: O eixo de uma das bombas principais fundiu por excesso de pressão. Você perdeu 1 bomba de extração!",
        'tipo': 'perda_bomba',
        'quantidade': 1
    },
    {
        'nome_curto': 'Bolsão de Alta Pressão',
        'msg_celular': f"{AMARELO}PETROLÍFERA{RESET}: Suas sondas atingiram um reservatório de alta pressão! A extração disparou e rendeu +900 barris direto no estoque.",
        'tipo': 'bonus_estoque',
        'barris': 900
    },
    {
        'nome_curto': 'Alta Histórica do Brent',
        'msg_celular': f"{AMARELO}MERCADO INTERNACIONAL{RESET}: Conflitos globais fizeram o preço do barril disparar! Investidores pagaram um bônus imediato de $1.500.000,00 pela sua produção.",
        'tipo': 'bonus_dinheiro',
        'valor': 1_500_000
    }
]
    contratos_petrolifera = [
    {
        'nome': 'Aether Petroquímica S.A.',
        'representante': 'Dr. Henrique Vasconcelos',
        'multiplicador_contrato': 1.4,
        'tempo_restante': 300,
        'info': 'Fornecimento contínuo de óleo cru para refino de polímeros industriais.'
    },
    {
        'nome': 'Vanguardia Energia Global',
        'representante': 'Camila Montenegro',
        'multiplicador_contrato': 1.8,
        'tempo_restante': 180,
        'info': 'Demanda emergencial para abastecer termelétricas na região sudeste.'
    },
    {
        'nome': 'Titan Óleo & Gás Ltda.',
        'representante': 'Roberto Tavares',
        'multiplicador_contrato': 1.2,
        'tempo_restante': 600,
        'info': 'Contrato de longo prazo com estabilidade garantida para exportação.'
    },
    {
        'nome': 'Nórdica Combustíveis Marítimos',
        'representante': 'Astrid Lindqvist',
        'multiplicador_contrato': 2.1,
        'tempo_restante': 120,
        'info': 'Abastecimento expresso de navios cargueiros no porto internacional.'
    },
    {
        'nome': 'Solis Química Pesada',
        'representante': 'Fernanda Alencar',
        'multiplicador_contrato': 1.5,
        'tempo_restante': 240,
        'info': 'Compra de barris para produção de fertilizantes e derivados agrícolas.'
    },
    {
        'nome': 'Apex Aviação & Turbinas',
        'representante': 'Comandante Marcos Silveira',
        'multiplicador_contrato': 2.4,
        'tempo_restante': 90,
        'info': 'Contrato urgente para refino de querosene de aviação de alta octanagem.'
    },
    {
        'nome': 'Horizonte Azul Logística',
        'representante': 'Juliana Ferraz',
        'multiplicador_contrato': 1.3,
        'tempo_restante': 480,
        'info': 'Abastecimento de frotas rodoviárias de transporte de cargas pesadas.'
    },
    {
        'nome': 'Krakatoa Perfurações & Refino',
        'representante': 'Igor Sokolov',
        'multiplicador_contrato': 1.9,
        'tempo_restante': 150,
        'info': 'Parceria estratégica para cobrir déficit de produção em plataformas offshore.'
    },
    {
        'nome': 'Ouro Negro Investimentos',
        'representante': 'Beatriz Castilho',
        'multiplicador_contrato': 2.5,
        'tempo_restante': 60,
        'info': 'Compra especulativa relâmpago devido à alta repentina da bolsa.'
    },
    {
        'nome': 'Meridiano Transportes Ferroviários',
        'representante': 'Carlos Eduardo Nogueira',
        'multiplicador_contrato': 1.25,
        'tempo_restante': 540,
        'info': 'Fornecimento de diesel pesado para locomotivas de mineração.'
    },
    {
        'nome': 'Atlas Lubrificantes Industriais',
        'representante': 'Renata Bittencourt',
        'multiplicador_contrato': 1.45,
        'tempo_restante': 320,
        'info': 'Matéria-prima selecionada para óleos sintéticos de alta performance.'
    },
    {
        'nome': 'Zênite Engenharia & Asfalto',
        'representante': 'Eng. Paulo Ricardo',
        'multiplicador_contrato': 1.35,
        'tempo_restante': 400,
        'info': 'Produção de betume e piche para obras de pavimentação de rodovias.'
    },
    {
        'nome': 'Omega Termoelétrica Nacional',
        'representante': 'Dr. Samuel Queiroz',
        'multiplicador_contrato': 1.75,
        'tempo_restante': 200,
        'info': 'Reserva de emergência para evitar apagões durante o período de seca.'
    },
    {
        'nome': 'Valquíria Defesa & Aeroespacial',
        'representante': 'Coronel Helena Vance',
        'multiplicador_contrato': 2.8,
        'tempo_restante': 75,
        'info': 'Contrato militar sigiloso para combustíveis de foguetes e jatos.'
    },
    {
        'nome': 'Pangeia Plásticos & Resinas',
        'representante': 'Thiago Mendes',
        'multiplicador_contrato': 1.4,
        'tempo_restante': 280,
        'info': 'Fornecimento regular de nafta petroquímica para embalagens.'
    },
    {
        'nome': 'Ciclone Motores & Maquinário',
        'representante': 'Larissa Guimarães',
        'multiplicador_contrato': 1.6,
        'tempo_restante': 210,
        'info': 'Testes de bancada e abastecimento de geradores industriais.'
    },
    {
        'nome': 'Boreal Exportação de Commodities',
        'representante': 'Arthur Pendelton',
        'multiplicador_contrato': 2.0,
        'tempo_restante': 140,
        'info': 'Lote fechado para embarque imediato rumo ao mercado europeu.'
    },
    {
        'nome': 'Vulcano Siderurgia & Metal',
        'representante': 'Gerson Antunes',
        'multiplicador_contrato': 1.55,
        'tempo_restante': 260,
        'info': 'Óleo combustível para alimentação de altos-fornos siderúrgicos.'
    },
    {
        'nome': 'Espectro Energia Limpa & Híbrida',
        'representante': 'Dra. Sofia Marinho',
        'multiplicador_contrato': 1.3,
        'tempo_restante': 450,
        'info': 'Transição energética com compensação de carbono em usinas híbridas.'
    },
    {
        'nome': 'Netuno Frota Pesqueira',
        'representante': 'Capitão Jonas Braga',
        'multiplicador_contrato': 1.15,
        'tempo_restante': 700,
        'info': 'Contrato popular para abastecer barcos pesqueiros no litoral.'
    },
    {
        'nome': 'Hyperion Consórcio Energético',
        'representante': 'Viktor Krum',
        'multiplicador_contrato': 2.2,
        'tempo_restante': 110,
        'info': 'Aquisição agressiva de barris para cobrir metas trimestrais.'
    },
    {
        'nome': 'Alvorada Agroindústria S.A.',
        'representante': 'Patrícia Lemos',
        'multiplicador_contrato': 1.35,
        'tempo_restante': 380,
        'info': 'Diesel agrícola para colheitadeiras e tratores no interior.'
    },
    {
        'nome': 'Delta Química Fina',
        'representante': 'Dr. Otávio Mesquita',
        'multiplicador_contrato': 1.7,
        'tempo_restante': 190,
        'info': 'Solventes industriais derivados de petróleo leve de baixa acidez.'
    },
    {
        'nome': 'Fênix Recuperação Ambiental',
        'representante': 'Mariana Peixoto',
        'multiplicador_contrato': 1.5,
        'tempo_restante': 250,
        'info': 'Reprocessamento de resíduos oleosos e lubrificantes reciclados.'
    },
    {
        'nome': 'Colosso Mineração & Extração',
        'representante': 'Brutus Cavalcanti',
        'multiplicador_contrato': 1.85,
        'tempo_restante': 170,
        'info': 'Abastecimento pesado para caminhões fora-de-estrada gigantes.'
    },
    {
        'nome': 'Ícaro Linhas Aéreas Regionais',
        'representante': 'Daniela Rocha',
        'multiplicador_contrato': 1.95,
        'tempo_restante': 160,
        'info': 'Expansão de malha aérea exige estoque extra de combustível.'
    },
    {
        'nome': 'Cronos Relojoaria & Precisão',
        'representante': 'Sebastião Valente',
        'multiplicador_contrato': 2.3,
        'tempo_restante': 100,
        'info': 'Micro-lubrificantes ultra refinados para maquinário de precisão.'
    },
    {
        'nome': 'Gaia Fertilizantes Naturais',
        'representante': 'Cláudia Fonseca',
        'multiplicador_contrato': 1.25,
        'tempo_restante': 500,
        'info': 'Produção de ureia e amônia a partir de gás associado ao petróleo.'
    },
    {
        'nome': 'Orion Satélites & Propulsão',
        'representante': 'Dr. Alan Turinger',
        'multiplicador_contrato': 3.0,
        'tempo_restante': 50,
        'info': 'Propelente RP-1 ultra purificado para lançamento orbital iminente.'
    },
    {
        'nome': 'Tritão Plataforma Sul',
        'representante': 'Lucas Siqueira',
        'multiplicador_contrato': 1.65,
        'tempo_restante': 220,
        'info': 'Reforço de estoque após manutenção programada em dutos submarinos.'
    },
    {
        'nome': 'Aurora Boreal Petroquímica',
        'representante': 'Freya Lindholm',
        'multiplicador_contrato': 1.8,
        'tempo_restante': 185,
        'info': 'Importação direta para abastecer reservas estratégicas de inverno.'
    },
    {
        'nome': 'Sparta Construção Pesada',
        'representante': 'Leônidas Martins',
        'multiplicador_contrato': 1.45,
        'tempo_restante': 310,
        'info': 'Combustível para escavadeiras e guindastes em megaprojetos.'
    },
    {
        'nome': 'Elysium Resorts & Cruzeiros',
        'representante': 'Valéria Monteiro',
        'multiplicador_contrato': 1.9,
        'tempo_restante': 155,
        'info': 'Óleo marítimo de baixo enxofre para transatlânticos de luxo.'
    },
    {
        'nome': 'Gênesis Laboratórios Farmacêuticos',
        'representante': 'Dra. Helena Costa',
        'multiplicador_contrato': 2.05,
        'tempo_restante': 130,
        'info': 'Vaselina medicinal e compostos petroquímicos para fármacos.'
    },
    {
        'nome': 'Hércules Guindastes & Cargas',
        'representante': 'Jorge Sampaio',
        'multiplicador_contrato': 1.3,
        'tempo_restante': 420,
        'info': 'Operações portuárias contínuas de carga e descarga de contêineres.'
    },
    {
        'nome': 'Nexus Telecom & Geradores',
        'representante': 'Felipe Diniz',
        'multiplicador_contrato': 1.5,
        'tempo_restante': 270,
        'info': 'Diesel reserva para data centers e torres de transmissão.'
    },
    {
        'nome': 'Pégaso Entregas Expressas',
        'representante': 'Amanda Vasques',
        'multiplicador_contrato': 1.4,
        'tempo_restante': 330,
        'info': 'Abastecimento de vans e caminhões urbanos de entrega rápida.'
    },
    {
        'nome': 'Poseidon Salvamento Marítimo',
        'representante': 'Comandante Raul Neves',
        'multiplicador_contrato': 2.15,
        'tempo_restante': 115,
        'info': 'Operação de resgate em alto-mar exige abastecimento prioritário.'
    },
    {
        'nome': 'Quimera Tintas & Vernizes',
        'representante': 'Sérgio Mallmann',
        'multiplicador_contrato': 1.35,
    'tempo_restante': 390,
    'info': 'Resinas alquídicas e aguarrás para indústria automotiva.'
    },
    {
    'nome': 'Ragnarok Demolições & Terraplanagem',
    'representante': 'Torvald Eriksson',
    'multiplicador_contrato': 1.6,
    'tempo_restante': 230,
    'info': 'Maquinário pesado operando 24 horas por dia em canteiros de obras.'
    },
    {
    'nome': 'Soberana Refinaria do Vale',
    'representante': 'Dona Marta Queiroz',
    'multiplicador_contrato': 1.2,
    'tempo_restante': 650,
    'info': 'Parceria regional tradicional com compra garantida de toda produção.'
    },
    {
    'nome': 'Tempestade Energia Eólica & Backup',
    'representante': 'Eng. Caio Castro',
    'multiplicador_contrato': 1.55,
    'tempo_restante': 245,
    'info': 'Geradores a diesel de respaldo para dias sem vento no parque eólico.'
    },
    {
    'nome': 'Utopia Cidades Inteligentes',
    'representante': 'Dr. Rafael Drummond',
    'multiplicador_contrato': 1.75,
    'tempo_restante': 195,
    'info': 'Asfalto ecológico e polímeros para infraestrutura urbana moderna.'
    },
    {
    'nome': 'Vértice Borrachas & Pneus',
    'representante': 'Luciana Pires',
    'multiplicador_contrato': 1.45,
    'tempo_restante': 290,
    'info': 'Negro de fumo e elastômeros sintéticos para fabricação de pneus.'
    },
    {
    'nome': 'Wotan Indústria Bélica',
    'representante': 'General Augusto Franco',
    'multiplicador_contrato': 2.6,
    'tempo_restante': 80,
    'info': 'Produção acelerada de blindados e veículos táticos terrestres.'
    },
    {
    'nome': 'Xangri-Lá Turismo & Aviação',
    'representante': 'Bianca Toledo',
    'multiplicador_contrato': 1.85,
    'tempo_restante': 165,
    'info': 'Alta temporada turística dispara voos fretados para o litoral.'
    },
    {
    'nome': 'Yggdrasil Papel & Celulose',
    'representante': 'Gustavo Silveira',
    'multiplicador_contrato': 1.3,
    'tempo_restante': 460,
    'info': 'Caldeiras industriais e transporte florestal de madeira.'
    },
    {
    'nome': 'Zeus Alta Tensão & Energia',
    'representante': 'Dr. Alexandre Magno',
    'multiplicador_contrato': 2.25,
    'tempo_restante': 105,
    'info': 'Óleo isolante mineral para transformadores de subestações elétricas.'
    },
    {
    'nome': 'Cérbero Segurança & Blindados',
    'representante': 'Major Rodrigo Faro',
    'multiplicador_contrato': 1.7,
    'tempo_restante': 205,
    'info': 'Frota de carros-fortes operando em rota interestadual.'
    },
    {
    'nome': 'Atlântida Pesquisa Submarina',
    'representante': 'Dra. Marina Silvares',
    'multiplicador_contrato': 2.45,
    'tempo_restante': 85,
    'info': 'Expedição oceanográfica profunda com navios-sonda de última geração.'
    }
    ]

    def atualizar_contratos_globais():
        global lista_contratos_petrol
        
        nivel_atual = negocios['Petrolifera']['nivel']
        
        # Define o limite pelo nível
        if nivel_atual <= 2:
            mult_maximo = 1.5
        elif nivel_atual <= 5:
            mult_maximo = 2.0
        elif nivel_atual <= 8:
            mult_maximo = 2.5
        else:
            mult_maximo = 99.0

        # Filtra da lista fixa de 50 contratos
        validos = [c for c in contratos_petrolifera if c['multiplicador_contrato'] <= mult_maximo]
        
        # Joga 3 contratos sorteados direto na sua lista global
        lista_contratos_petrol = sample(validos, min(3, len(validos)))

    TEMPO_AT_CONTRATO = 15
    tempo_corrido = 0
    ingnição = True

    TEMPO_UP_EXTRAIR = 8
    tempo_extrair_corrido = 0

    TEMPO_EVENTOS = 30
    tempo_eventos_corrido = 0

    bonus_barril_evento = 0

    TEMPO_GERAR_CONTA = 7

    global passou_fome
    while True:
        sleep(1)
        # 1. SEGURANÇA: Só roda se o arquivo existir
        if not os.path.exists('empresa.json'):
            sleep(15)
            continue
            
        # 2. SEGURANÇA: Só roda se o jogador de fato JÁ POSSUI a Petrolifera comprada
        if not negocios.get('possui_empresas', {}).get('Petrolifera', False):
            sleep(15)
            continue

        if passou_fome:
            sleep(30)
            continue

        if negocios['cont_contas'].count('Petrolifera') == 3:
            sleep(15)
            continue

        petro_lvl = negocios['Petrolifera']['nivel']
        barril_estoque = negocios['Petrolifera']['barris_estoque']
        posse_bombas = negocios['Petrolifera']['bombas']
        ver_contrato_on = negocios['Petrolifera']['contrato']['contrato_ativo']
        tempo_restante_contrato = negocios['Petrolifera']['contrato']['tempo_restante']
        multi_valor_contrato = negocios['Petrolifera']['contrato']['multiplicador_contrato']

        barris_para_venda = negocios['Petrolifera']['qnt_para_venda']


        if petro_lvl == 0:
            continue
        
        if not ver_contrato_on and ingnição:
            atualizar_contratos_globais()
            ingnição = False
        elif not ver_contrato_on and tempo_corrido == TEMPO_AT_CONTRATO:
            atualizar_contratos_globais()
            tempo_corrido = 0
        elif not ver_contrato_on:
            tempo_corrido += 1
        else:
            if negocios['Petrolifera']['contrato']['tempo_restante'] > 0:
                negocios['Petrolifera']['contrato']['tempo_restante'] -= 1
            else:
                negocios['Petrolifera']['contrato']['multiplicador_contrato'] = 1
                negocios['Petrolifera']['contrato']['contrato_ativo'] = False
                atualizar_contratos_globais()

        if tempo_extrair_corrido == TEMPO_UP_EXTRAIR:
            if barril_estoque >= barris_para_venda:
                valor_por_barril = (2000 + bonus_barril_evento) + (400 * petro_lvl)

                valor_ganho = 0

                for _ in range(barril_estoque):
                    valor_ganho += valor_por_barril * multi_valor_contrato

                receber_dinheiro(valor_ganho)
                if not ver_contrato_on:
                    enviar_not(f'{VERDE}PETROLÍFERA{RESET}: A venda de {barril_estoque} barris rendeu ${valor_ganho:,.2f}.')
                else:
                    enviar_not(f'{AZUL}PETROLÍFERA{RESET}: A venda de {barril_estoque} barris rendeu ${valor_ganho:,.2f}, com acrescimo de {multi_valor_contrato}x por barril.')
                
                if negocios['reconhecimento_empresas']['Petrolifera'] < 1000:
                    negocios['reconhecimento_empresas']['Petrolifera'] += randint(0,4)
                    if negocios['reconhecimento_empresas']['Petrolifera'] > 1000:
                        negocios['reconhecimento_empresas']['Petrolifera'] = 1000
                
                
                salvar_dados('jogador')
                negocios['Petrolifera']['barris_estoque'] = 0
            else:
                capacidade_puxar_base = 1

                capacidade_puxar = (capacidade_puxar_base + petro_lvl) * posse_bombas

                negocios['Petrolifera']['barris_estoque'] += capacidade_puxar
            tempo_extrair_corrido = 0
        else:
            tempo_extrair_corrido += 1

                #APLICAR CONTA#
        
        if TEMPO_GERAR_CONTA > 0:
            TEMPO_GERAR_CONTA -= 1
        else:
            divida = (petro_lvl * 90_000) * uniform(1.8,2.9) * (posse_bombas / 2)
            negocios['cont_contas'].append('Petrolifera')
            idx = negocios['cont_contas'].count('Petrolifera')
            negocios['valor_contas'][f'Nº{idx}| Petrolifera'] = divida
            TEMPO_GERAR_CONTA = 7
            enviar_not(f'{AZUL}ADMINISTRAÇÃO{RESET}: Nova conta recebida | Nº{idx}| Petrolifera |')
            if idx >= 3:
                enviar_not(f'{VERMELHO}Petrolifera{RESET}: Seu limite de contas em atraso chegou.\nParando os trabalhos até pagar a dívida.')

        # --- SISTEMA DE EVENTOS / ACIDENTES (Ex: 5% de chance a cada ciclo) ---
        if tempo_eventos_corrido == TEMPO_EVENTOS:
            if random() < 0.05:
                evento = choice(eventos_petrolifera)
                negocios['Petrolifera']['acidente'] = evento['nome_curto']
                
                # 1. Multa ou prejuízo direto no banco
                if evento['tipo'] == 'multa':
                    levar_multa(evento['valor'])
                    enviar_not(evento['msg_celular'])
                    
                # 2. Perda parcial do estoque atual de barris
                elif evento['tipo'] == 'perda_estoque':
                    estoque_atual = negocios['Petrolifera']['barris_estoque']
                    negocios['Petrolifera']['barris_estoque'] = int(estoque_atual * (1 - evento['porcentagem']))
                    enviar_not(evento['msg_celular'])
                    
                # 3. Quebra de bomba 
                elif evento['tipo'] == 'perda_bomba':
                    if negocios['Petrolifera']['bombas'] > 0:
                        negocios['Petrolifera']['bombas'] -= evento['quantidade']
                        enviar_not(evento['msg_celular'])
                    else:
                        enviar_not(f'{VERMELHO}PETROLÍFERA{RESET}: {AMARELO}AVISO{RESET}, Sua petrolífera está sem bombas!')
                        
                # 4. Descoberta de bolsão (adiciona barris direto no estoque)
                elif evento['tipo'] == 'bonus_estoque':
                    negocios['Petrolifera']['barris_estoque'] += evento['barris']
                    enviar_not(evento['msg_celular'])
                    
                # 5. Bônus em dinheiro direto no banco
                elif evento['tipo'] == 'bonus_dinheiro':
                    receber_dinheiro(evento['valor'])
                    enviar_not(evento['msg_celular'])
                    bonus_barril_evento = evento['valor']
                    
                tempo_eventos_corrido = 0
                salvar_dados('jogador') 
            else:
                negocios['Petrolifera']['acidente'] = 'Nenhum'
                tempo_eventos_corrido = 0
                bonus_barril_evento = 0
        else:
            tempo_eventos_corrido += 1

        # --- SALVAMENTO UNIFICADO DA EMPRESA ---
        salvar_dados('empresa', negocios)
def trhead_radar():
    while True:
        if jogador.radar:
            while jogador.tempo_radar > 1:
                jogador.tempo_radar -= 1
                sleep(1)   
            jogador.radar= False
            jogador.tempo_radar = 0
            enviar_not(f'{VERMELHO}RADAR{RESET}: {AMARELO}DESATIVADO...{RESET}')
            salvar_dados('jogador')
        else:
            sleep(1.5)

# MECANISMO DE PAGAMENTO
def receber_dinheiro(quantidade,preferencia=jogador.prefere):
    teste = jogador.carteira + quantidade
    if teste <= 5_000_000:
        jogador.carteira += quantidade
    else:
        if preferencia == 'cofre' and jogador.tem_cofre:
            jogador.cofre += quantidade
        else:
            jogador.banco += quantidade
    logs.append(f'{VERDE}${quantidade:,.2f}{RESET}')
    if len(logs) >= 10:
        logs.pop(0)
def pagamento(ValorPagar):
    if jogador.carteira >= ValorPagar:
        jogador.carteira -= ValorPagar
        logs.append(f'{VERMELHO}${ValorPagar:,.2f}{RESET}')
        if len(logs) >= 10:
            logs.pop(0)
        return True
    elif jogador.banco >= ValorPagar:
        jogador.banco -= ValorPagar
        enviar_not(f'{AZUL}BANCO{RESET}: FOI AUTORIZADO A UMA COMPRA NO VALOR DE ${ValorPagar:,.2f}')
        logs.append(f'{VERMELHO}${ValorPagar:,.2f}{RESET}')
        if len(logs) >= 10:
            logs.pop(0)
        return True
    elif jogador.tem_cofre and jogador.cofre >= ValorPagar:
        jogador.cofre -= ValorPagar
        enviar_not(f'{AZUL}BANCO{RESET}: FOI AUTORIZADO A UMA COMPRA NO VALOR DE ${ValorPagar:,.2f}\nUTILIZANDO O DINHEIRO DO {AZUL}COFRE{RESET}')
        logs.append(f'{VERMELHO}${ValorPagar:,.2f}{RESET}')
        if len(logs) >= 10:
            logs.pop(0)
        return True
    else:
        return False
def levar_multa(facada):
    jogador.banco -= facada
    logs.append(f'{VERMELHO}${facada:,.2f}/MULTA{RESET}')
    if len(logs) >= 10:
        logs.pop(0)
#INFORMAR VALORES GANHOS/GASTOS:
logs = []




#TRHEADS FICARÃO AQUI PARA BAIXO:
threading.Thread(target=fome,daemon=True).start()
threading.Thread(target=miner_gpu,daemon=True).start()
threading.Thread(target=banco_render_imposto,daemon=True).start()
threading.Thread(target=thread_producao_fazenda,daemon=True).start()
threading.Thread(target=thread_Transporte,daemon=True).start()
threading.Thread(target=thread_Petrolifera,daemon=True).start()
threading.Thread(target=trhead_radar,daemon=True).start()
#-------------ACIMA: PARTE FUNDAMENTAL PARA O FUNCIONAMENTO DO JOGO---------------ABAIXO: MECÂNICAS DO JOGO--------------------------------#

#INFO DO JOGO:
info_game = f'''
VERSÃO: 8.5
NOTA UPDATE: Ajustes no comportamento de código. CONTAS ADICIONADAS, fiquem atentos na prefeitura (P) Para que suas empresas não parem\nde trabalhar por excesso de dívidas!
UPDATE FUTURO: Interações entre jogadores (online) e MAIS minigames... (porque não?) {VERMELHO}| ADIADO PARA VERSÃO 9 |{RESET}'''

#RANKING ONLINE:
def tela_ranking():
    limpar()
    centralizando_colorido(AMARELO, f'{VERDE}| RANKING GLOBAL |{AMARELO}', '=')
    print('Carregando dados do servidor...')
    atualizar_ranking()
    # Puxa a lista pronta do online.py
    lista_top = mostrar_top_ranking(limite=10)
    
    limpar()
    
    
    if lista_top is None:
        print(f'{VERMELHO}Erro ao conectar com o servidor. Verifique sua internet.{RESET}')
    elif len(lista_top) == 0:
        print('Nenhum jogador registrado no ranking ainda.')
    elif jogador.BANIDO:
        print(f'''{VERMELHO}DEVIDO SUA FALTA DE HONESTIDADE PARA COM O JOGO E CONSEQUENTEMENTE PARA OS JOGADORES
        VOCÊ NÃO PODERÁ JOGAR COM RANKING ATÉ A SEGUNDA ORDEM.{RESET} - Atenciosamente, Arthur-{AMARELO}DEV{RESET}''')
    else:
        centralizando_colorido(AMARELO,f'{AZUL}| OS TOP 10 MAIS RICOS |{AMARELO}','$',100)
        for pos, p in enumerate(lista_top, start=1):
            print(f"{pos}º | {p['nome'] if p['nome'] != jogador.nome else p['nome'] + ' | ' + f'{VERDE}EU{RESET}'} | ${p['patrimonio']:,.2f} | Créditos: {AZUL}$c{p['Créditos']:,.2f}{RESET} | {p['titulo']}")
            if p['bobao']:
                print(f'{VERMELHO}O jogador {p['nome']} ACHA que é esperto, mas usou cheat no código... Jájá ele some do ranking.{RESET}')
            linha_caracter(cor=AZUL,vezes=100)

            
            
    linha_caracter(cor=AMARELO,vezes=100)
    input('\n[ENTER PARA VOLTAR]')

update_disponivel = checar_atualizacao()

#-------------ACIMA: PARTE FUNDAMENTAL PARA O FUNCIONAMENTO DO JOGO---------------ABAIXO: MECÂNICAS DO JOGO--------------------------------#


#DEFS PARA LOJA/BANCO/GARAGEM E COISAS FUNDAMENTAS:

#CONFIGURAÇÕES:
def config():
    in_config = True
    global musica_fundo
    while in_config:
        limpar()
        centralizando_colorido(AZUL,' CONFIGURAÇÃO ','/')
        linha_caracter(cor=AZUL)
        print(f'[1] SOM DA NOTIFICAÇÃO DO CELULAR: {f'{AZUL}ATIVO{RESET}' if jogador.som_not else f'{VERMELHO}DESLIGADO{RESET}'}')
        print(f'[2] ALTERAR SOM DE FUNDO | SOM ATUAL: {jogador.nome_som}')
        print('[3] INFO')
        linha_caracter(cor=AZUL)
        opc = input('[ENTER/SAIR]: ').strip()
        if opc == '':
            in_config= False
            break
        elif opc == '1':
            if jogador.som_not:
                jogador.som_not = False
                salvar_dados('jogador')
            else:
                jogador.som_not = True
                salvar_dados('jogador')
        elif opc == '2':
            musicas = True
            opções_musicas = ['Jazz','Rock','Pop','Miau','Cyber']
            nome_arquivo_dict_music = {'Jazz':'merged.wav','Rock':'Rock.mp3','Pop':'Pop.mp3','Miau':'Miau.mp3','Cyber':'Cyber.mp3'}
            while musicas:
                limpar()
                centralizando_colorido(VERMELHO,f'{AMARELO}MUSICAS{VERMELHO}')
                for i,nome in enumerate(opções_musicas,start=1):
                    if jogador.nome_som != nome:
                        print(f'[{i}] | SOM: {nome:<10} | ESCOLHER')
                    else:
                        print(f'[{i}] | SOM: {nome:<10} | {AZUL}ATIVO{RESET}')
                linha_caracter(cor=AMARELO)
                opc = input('[ENTER/SAIR]: ').strip()
                if opc == '':
                    musicas = False
                    break
                elif opc.isdigit():
                    idx = int(opc) - 1
                    if idx >= 0 and idx < len(opções_musicas):
                        som_escolhido = opções_musicas[idx]
                        if som_escolhido == jogador.nome_som:
                            print(f'Você já esta utilizando a música "{jogador.nome_som}".')
                            sleep(2)
                            continue
                        print('SOM ALTERADO')
                        jogador.nome_som = som_escolhido
                        jogador.arquivo_som = nome_arquivo_dict_music[som_escolhido]
                        musica_fundo.stop()
                        musica_fundo = tocar_som(jogador.arquivo_som,0.3,-1)
                        salvar_dados('jogador')
                        sleep(1)
                    else:
                        print('INVÁLIDO')
                        sleep(2)
        elif opc == '3':
            limpar()
            print('INFO-GAME:')
            print(info_game)
            linha_caracter()
            input('[ENTER/SAIR]')


#LUGARES:
def banco():
    in_banco = True
    while in_banco:
        txt_saldo = f"SALDO: ${jogador.banco:,.2f}"
        txt_cofre = f"COFRE: ${jogador.cofre:,.2f}"

        # 2. A largura agora se adapta automaticamente ao maior valor (com +2 espaços de folga)
        largura = max(len(txt_saldo), len(txt_cofre), 25) + 2

        pad_saldo = " " * (largura - len(txt_saldo))
        pad_cofre = " " * (largura - len(txt_cofre))

        # 3. Formatação com cores
        cor_saldo = VERMELHO if jogador.banco < 0 else VERDE
        cor_val_saldo = VERMELHO if jogador.banco < 0 else AMARELO
        rend_formatado = ultimo_rendimento if isinstance(ultimo_rendimento, str) else f"{VERDE}${ultimo_rendimento:,.2f}{RESET}"
        limpar()
        centralizando_colorido(AMARELO,f'{VERDE}--BANCO MUNDIAL--{AMARELO}')
        print(f"{cor_saldo}SALDO{RESET}: {cor_val_saldo}${jogador.banco:,.2f}{RESET}{pad_saldo}| ÚLTIMO RENDIMENTO: {rend_formatado}")
        if jogador.tem_cofre:
            print(f"{AMARELO}COFRE{RESET}: {VERDE}${jogador.cofre:,.2f}{RESET}{pad_cofre}| [G] Transferir (Banco <-> Cofre)\n")

        linha_caracter('=',AMARELO)
        depositar = input(
            f'[1] Depositar [2] Retirar | [3] Depositar TUDO [4] Retirar TUDO\n'
            f'{f"{"COFRE".center(53, " ")}\n[5] Depositar [6] Retirar | [7] Depositar TUDO [8] Retirar TUDO\n" if jogador.tem_cofre else ""}'
            f'{AMARELO}{"=" * 70}{RESET}\n'
            f'[enter/sair]: '
        ).strip().upper()
        


        if depositar == '1':
            if jogador.carteira >= 0.01:
                print(f'CARTEIRA: ${jogador.carteira:,.2f}')
                print(f'{AMARELO}QUANTIA: $',end='')
                try:
                    valor = input(RESET).replace(',', '.')
                    if valor == '':
                        continue
                    traduzido = tradutor_quantia(valor)
                    if traduzido <= 0 or traduzido > jogador.carteira:
                        raise ValueError
                    else:
                        jogador.banco += traduzido
                        jogador.carteira -= traduzido
                        print(f'Dinheiro depositado! Valor: ${traduzido:,.2f}')
                        salvar_dados('jogador')
                        sleep(2)
                except ValueError:
                    print(f'{VERMELHO}VALOR INVÁLIDO!{RESET}')
                    sleep(2)
            else:
                print('Sem dinheiro para depositar...')
                sleep(2)
        elif depositar == '2':
            if jogador.banco >= 0.01:
                print(f'{AMARELO}QUANTIA: $',end='')
                try:
                    valor = input(RESET).replace(',', '.')
                    if valor == '':
                        continue
                    traduzido = tradutor_quantia(valor)
                    if traduzido <= 0 or traduzido > jogador.banco:
                        raise ValueError
                    else:
                        
                        teste = traduzido + jogador.carteira
                        if teste > 5_000_000:
                            print('Você não pode carregar tanto dinheiro em espécie.')
                            sleep(3)
                            continue
                        jogador.banco -= traduzido
                        receber_dinheiro(traduzido)
                        print(f'Dinheiro retirado! Valor: ${traduzido:,.2f}')
                        salvar_dados('jogador')
                        sleep(2)
                except ValueError:
                    print(f'{VERMELHO}VALOR INVÁLIDO!{RESET}')
                    sleep(2)
            else:
                print('Sem dinheiro para sacar...')
                sleep(2)
        elif depositar == '3':
            if not jogador.carteira <= 0:
                jogador.banco += jogador.carteira
                print(f'TODA a quantia de {AMARELO}${jogador.carteira:,.2f}{RESET} foi depositada')
                jogador.carteira = 0
                salvar_dados('jogador')
                sleep(2)
            else:
                print('Sem dinheiro para depositar...')
                sleep(2)
        elif depositar == '4': 
            LIMITE_CARTEIRA = 5_000_000

            if jogador.banco <= 0:
                print('Sem dinheiro para sacar...')
                sleep(2)
            elif jogador.carteira >= LIMITE_CARTEIRA:
                print('Sua carteira já atingiu o limite máximo de $5,000,000.00!')
                sleep(2)
            else:
                espaco_livre = LIMITE_CARTEIRA - jogador.carteira
                valor_saque = min(jogador.banco, espaco_livre)
                
                receber_dinheiro(valor_saque)
                jogador.banco -= valor_saque
                
                print(f'A quantia de {AMARELO}${valor_saque:,.2f}{RESET} foi sacada')
                salvar_dados('jogador')
                sleep(2)      
        elif depositar == '5' and jogador.tem_cofre:
            if jogador.carteira >= 0.01:
                print(f'CARTEIRA: ${jogador.carteira:,.2f}')
                print(f'{AMARELO}QUANTIA: $',end='')
                try:
                    valor = input(RESET).replace(',', '.')
                    if valor == '':
                        continue
                    traduzido = tradutor_quantia(valor)
                    if traduzido <= 0 or traduzido > jogador.carteira:
                        raise ValueError
                    else:
                        jogador.cofre += traduzido
                        jogador.carteira -= traduzido
                        print(f'Dinheiro depositado! Valor: ${traduzido:,.2f}')
                        salvar_dados('jogador')
                        sleep(2)
                except ValueError:
                    print(f'{VERMELHO}VALOR INVÁLIDO!{RESET}')
                    sleep(2)
            else:
                print('Sem dinheiro para depositar...')
                sleep(2)
        elif depositar == '6' and jogador.tem_cofre:
            if jogador.cofre >= 0.01:
                print(f'{AMARELO}QUANTIA: $',end='')
                try:
                    valor = input(RESET).replace(',', '.')
                    if valor == '':
                        continue
                    traduzido = tradutor_quantia(valor)
                    if traduzido <= 0 or traduzido > jogador.cofre:
                        raise ValueError
                    else:
                        
                        teste = traduzido + jogador.carteira
                        if teste > 5_000_000:
                            print('Você não pode carregar tanto dinheiro em espécie.')
                            sleep(3)
                            continue
                        jogador.cofre -= traduzido
                        receber_dinheiro(traduzido)
                        print(f'Dinheiro retirado! Valor: ${traduzido:,.2f}')
                        salvar_dados('jogador')
                        sleep(2)
                except ValueError:
                    print(f'{VERMELHO}VALOR INVÁLIDO!{RESET}')
                    sleep(2)
            else:
                print('Sem dinheiro para sacar...')
                sleep(2)
        elif depositar == '7' and jogador.tem_cofre:
            if not jogador.carteira <= 0:
                jogador.cofre += jogador.carteira
                print(f'TODA a quantia de {AMARELO}${jogador.carteira:,.2f}{RESET} foi depositada')
                jogador.carteira = 0
                salvar_dados('jogador')
                sleep(2)
            else:
                print('Sem dinheiro para depositar...')
                sleep(2)
        elif depositar == '8' and jogador.tem_cofre:
            LIMITE_CARTEIRA = 5_000_000

            if jogador.cofre <= 0:
                print('Sem dinheiro para sacar...')
                sleep(2)
            elif jogador.carteira >= LIMITE_CARTEIRA:
                print('Sua carteira já atingiu o limite máximo de $5,000,000.00!')
                sleep(2)
            else:
                espaco_livre = LIMITE_CARTEIRA - jogador.carteira
                valor_saque = min(jogador.cofre, espaco_livre)
                
                receber_dinheiro(valor_saque)
                jogador.cofre -= valor_saque
                
                print(f'A quantia de {AMARELO}${valor_saque:,.2f}{RESET} foi sacada')
                salvar_dados('jogador')
                sleep(2)      

        elif depositar == 'G' and jogador.tem_cofre:
            gerenciando_cofre = True
            while gerenciando_cofre:
                limpar()
                centralizando_colorido(AMARELO, f'{AZUL}--TRANSFERÊNCIA--{AMARELO}')
                print(f'{VERDE}BANCO{RESET}: {AMARELO}${jogador.banco:,.2f}{RESET}  |  {AMARELO}COFRE{RESET}: {AMARELO}${jogador.cofre:,.2f}{RESET}')
                print(f'[1] Banco -> Cofre  |  [2] Cofre -> Banco  |  [3] TUDO Banco -> Cofre | [X] ALTERNAR PREFERÊNCIA DE PAGAMENTO: {f'{jogador.prefere}'.upper()} (ATUAL)')
                linha_caracter('=', AMARELO)
                direcao = input('[enter/sair]: ').strip().upper()
                if direcao == '':
                    gerenciando_cofre = False
                    break

                elif direcao == '3':
                    if jogador.banco > 0:
                        valor_transf = jogador.banco
                        jogador.cofre += valor_transf
                        jogador.banco = 0
                        print(f'TODA a quantia de {AMARELO}${valor_transf:,.2f}{RESET} foi transferida para o Cofre!')
                        salvar_dados('jogador')
                        sleep(2)
                    else:
                        print('Sem dinheiro no banco para transferir...')
                        sleep(2)

                elif direcao in ['1', '2']:
                    saldo_origem = jogador.banco if direcao == '1' else jogador.cofre
                    if saldo_origem >= 0.01:
                        print(f'{AMARELO}QUANTIA: $', end='')
                        try:
                            valor = input(RESET).replace(',', '.')
                            if valor == '':
                                continue
                            traduzido = tradutor_quantia(valor)
                            if traduzido <= 0 or traduzido > saldo_origem:
                                raise ValueError

                            if direcao == '1':
                                jogador.banco -= traduzido
                                jogador.cofre += traduzido
                                print(f'Transferido {AMARELO}${traduzido:,.2f}{RESET} para o Cofre!')
                            else:
                                jogador.cofre -= traduzido
                                jogador.banco += traduzido
                                print(f'Transferido {AMARELO}${traduzido:,.2f}{RESET} para o Banco!')

                            salvar_dados('jogador')
                            sleep(2)
                        except ValueError:
                            print(f'{VERMELHO}VALOR INVÁLIDO!{RESET}')
                            sleep(2)
                    else:
                        print('Sem dinheiro para transferir...')
                        sleep(2)

                elif direcao == 'X':
                    if jogador.prefere == 'banco':
                        jogador.prefere = 'cofre'
                    else:
                        jogador.prefere = 'banco'
                    salvar_dados('jogador')

                else:
                    print(f'{VERMELHO}OPÇÃO INVÁLIDA!{RESET}')
                    sleep(1.5)

        elif depositar == '':
            in_banco = False
            break

def comprar_marmita():
    pacotes = {'Pequeno':{'alimenta':15,'valor':30},'Médio':{'alimenta':30,'valor':80},'Grande':{'alimenta':80,'valor':100}}
    fominha = True
    while fominha:
        limpar()
        centralizando_colorido(VERMELHO,'I-FAMINTO')
        print('PACOTES:')
        for i,(pacote,infos) in enumerate(pacotes.items(),start=1):
            print(f'[{i}]-{pacote}:{AMARELO}${infos['valor']:,.2f}{RESET} | {infos['alimenta']} pontos de fome |')
        linha_caracter()
        marmita = input('[enter/sair]: ').strip()
        if marmita == '':
            fominha = False
            break
        elif marmita.isdigit():
            if jogador.fome > 95:
                print('Não tenho vondade de comer agora...')
                sleep(2)
            else:
                idx = int(marmita) - 1
                if idx >= 0 and idx < len(pacotes):
                    chaves_lista = list(pacotes.keys())
                    pacote_escolhido = chaves_lista[idx]

                    # 2. Acesse o dicionário de dentro direto do dicionário 'pacotes' principal!
                    infos_pacote = pacotes[pacote_escolhido]

                    # 3. Pega os valores usando as chaves internas
                    valor_pacote = infos_pacote['valor']
                    alimenta = infos_pacote['alimenta']
                    print(f'Você quer comprar o pacote {pacote_escolhido} por {AZUL}${valor_pacote}{RESET} ?')
                    accept = input('S/N: ').lower().strip()
                    if accept == 's':
                        if pagamento(valor_pacote):
                            jogador.fome += alimenta
                            if jogador.fome > 100:
                                jogador.fome = 100
                            salvar_dados('jogador')
                            print(f'Compra feita, fome atual:{jogador.fome}')
                            sleep(2)
                        else:
                            print('Sem dinheiro...')
                            sleep(2)

def garagem():
    in_garagem = True
    while in_garagem:
        limpar()
        centralizando_colorido(AMARELO,'GARAGEM')
        if jogador.inventario:
            for item in jogador.inventario:
                print(f'--{item}--'.center(70,' '))
        else:
            print()
            print(f'--VAZIO--'.center(70,' '))
            print()
        print('[enter para sair]'.center(70,' '))
        input()
        in_garagem = False
        break

def loja_itens():
    itens_comum = {}
    itens_luxo = {}
    in_shop = True
    itens = {'Carro popular':10_000,'Carro Executivo':80_000,'Notebook':1300,'Mansão':1_500_000,'Ilha Particular':5_000_000,
            'Helicóptero':700_000,'Telefone':1200,'ARMARIO p/ mineração': 380_000,'Iate':3_000_000,'Picareta':120,'Pá':300,'Apartamento Comum':35_000,'Escritório':45_000}
    for produto,valor in itens.items():
        if valor < 50_000:
            itens_comum[produto] = valor
        else:
            itens_luxo[produto] = valor
    loja = itens_comum 
    rotator = itens_luxo
    while in_shop:
        limpar()
        centralizando_colorido(AZUL,'LOJA MUNDIAL','+')
        if loja == itens_luxo:
            print(f'Sala: {AMARELO}Magnata{RESET}')
        else:
            print(f'Sala: {AZUL}Comum{RESET}')
        linha_caracter()
        for i, (nome, valor) in enumerate(sorted(loja.items(), key=lambda item: item[1]), start=1):
            if not nome in jogador.inventario:
                print(f'[{i}]-{nome}: {AMARELO}${valor:,.2f}{RESET}')
            else:
                print(f'[{i}]-{nome}: [{AZUL}COMPRADO{RESET}]')
        linha_caracter()
        shop_esc =  input('[enter/sair | E/Trocar Sala]: ').strip().upper()
        if shop_esc == '':
            in_shop = False
            break
        elif shop_esc == 'E':
            if rotator == itens_luxo:
                loja = itens_luxo
                rotator = itens_comum
            else:
                loja = itens_comum 
                rotator = itens_luxo
        elif shop_esc.isdigit():
            idx = int(shop_esc) - 1
            if idx >= 0 and idx < len(loja):
                itens_ordenados = sorted(loja.items(), key=lambda item: item[1]) 
                item_escolhido, valor_item = itens_ordenados[idx]
                if item_escolhido in jogador.inventario:
                    print(f'{AMARELO}VOCÊ JÁ POSSUI ESTE ITEM{RESET}')
                    sleep(2)
                else:
                    print(f'Você deseja comprar "{item_escolhido}" por {AMARELO}${valor_item:,.2f}{RESET}')
                    confirmar = input('[S/N]: ').lower().strip()
                    if confirmar == 's':
                        if pagamento(valor_item):
                            jogador.inventario.append(item_escolhido)
                            print(f'{AZUL}COMPRA FEITA{RESET}')
                            salvar_dados('jogador')
                            sleep(3)
                            if item_escolhido == 'Notebook':
                                if 'Telefone' in jogador.inventario:
                                    enviar_not(f'{AMARELO}APARECEU UMA NOVA OPÇÃO NA PREFEITURA{RESET}: Agora você pode contrartar um radar de investimento que lhe trás investimentos de melhor retorno e com baixo risco.')
                                else:
                                    print('RECOMENDO DAR UMA OLHADA NA PREFEITURA')
                                    sleep(2)
                        else:
                            print(f'{VERMELHO}SEM DINHEIRO{RESET}')
                            sleep(3)

def loja_roupas():
    in_LjRoupas = True
    ala_roupas = True
    ala_acessorio = False
    while in_LjRoupas:
        limpar()
        itens = {'Roupa casual':120,'Kit moletom':2000,'Smoking básico': 12000,'Smoking Platina Premium':40000,'Túnica DISCO party':80000,'Smoking Ator Vintage': 1000000}
        acessórios = {'Relógio de ouro':800,'Óculos escuros':500,'Chaveiro dourado':700,'Bootom banhado a ouro': 80, 'Anel de diamante': 6000,'Luva de pedras preciosas': 1000000}
        pontos_status = {'Relógio de ouro':4,'Óculos escuros':20,'Roupa casual':7,'Kit moletom':70,'Smoking básico': 120,'Smoking Platina Premium':400,'Smoking Ator Vintage': 1000
                        ,'Chaveiro dourado':100,'Bootom banhado a ouro': 10, 'Anel de diamante': 800,'Luva de pedras preciosas': 1000,'Túnica DISCO party':900,}
        if ala_roupas:
            ala = itens
            centralizando_colorido(AMARELO,'ROUPAS','º')
            for i,(nome,valor) in enumerate(ala.items(),start=1):
                if not nome in jogador.guarda_roupa:
                    print(f'[{i}]-{nome}: {AMARELO}${valor:,.2f}{RESET}')
                elif nome == jogador.roupa:
                    print(f'{VERDE}[{i}]-{nome}: [EM USO]{RESET}')
                else:
                    print(f'[{i}]-{nome}: [{AZUL}EQUIPAR{RESET}]')
        elif ala_acessorio:
            ala = acessórios
            centralizando_colorido(AZUL,'ACESSÓRIOS','V')
            for i,(nome,valor) in enumerate(ala.items(),start=1):
                if not nome in jogador.guarda_acessorio:
                    print(f'[{i}]-{nome}: {AMARELO}${valor:,.2f}{RESET}')
                else:
                    print(f'[{i}]-{nome}: [{AZUL}COMPRADO{RESET}]')
        linha_caracter()
        shop_esc =  input('[enter/sair | 0/Trocar sala]: ').strip()
        if shop_esc == '':
            in_LjRoupas = False
            break
        elif shop_esc == '0':
            ala_roupas = not ala_roupas
            ala_acessorio = not ala_acessorio
            continue
        elif shop_esc.isdigit():
            idx = int(shop_esc) - 1
            if idx >= 0 and idx < len(list(ala)):
                item_escolhido,valor_item = list(ala.items())[idx]
                if ala == itens:
                    if item_escolhido == jogador.roupa:
                        print(f'{AMARELO}VOCÊ JÁ ESTÁ USANDO ESTA ROUPA{RESET}')
                        sleep(2)
                    elif item_escolhido in jogador.guarda_roupa:
                        print(f'Você deseja usar "{item_escolhido}"?')
                        confirmar = input('[S/N]: ').lower().strip()
                        if confirmar == 's':
                            print('TROCA FEITA!')
                            jogador.status -= pontos_status[jogador.roupa]
                            jogador.status += pontos_status[item_escolhido]
                            jogador.roupa = item_escolhido
                            salvar_dados('jogador')
                            sleep(2)
                    else:
                        print(f'Você deseja comprar "{item_escolhido}" por {AMARELO}${valor_item:,.2f}{RESET}')
                        confirmar = input('[S/N]: ').lower().strip()
                        if confirmar == 's':
                            if pagamento(valor_item):
                                jogador.guarda_roupa.append(item_escolhido)
                                jogador.roupa = item_escolhido
                                jogador.status += pontos_status[item_escolhido]
                                print(f'{AZUL}COMPRA FEITA{RESET}')
                                salvar_dados('jogador')
                                sleep(3)
                            else:
                                print(f'{VERMELHO}SEM DINHEIRO{RESET}')
                                sleep(3)
                elif ala == acessórios:
                    if item_escolhido in jogador.guarda_acessorio:
                        print(f'{AMARELO}VOCÊ JÁ POSSUI ESTE ACESSÓRIO{RESET}')
                        sleep(2)
                    else:
                        print(f'Você deseja comprar "{item_escolhido}" por {AMARELO}${valor_item:,.2f}{RESET}')
                        confirmar = input('[S/N]: ').lower().strip()
                        if confirmar == 's':
                            if pagamento(valor_item):
                                jogador.guarda_acessorio.append(item_escolhido)
                                jogador.status += pontos_status[item_escolhido]
                                print(f'{AZUL}COMPRA FEITA{RESET}')
                                salvar_dados('jogador')
                                sleep(3)
                            else:
                                print(f'{VERMELHO}SEM DINHEIRO{RESET}')
                                sleep(3)

def loja_licencas():
    in_licencas = True
    licencas = {'CARTEIRA: B': 3700,'DIPLOMA: Técnico de T.I': 5500,'DIPLOMA: Mecânica': 9580,'DIPLOMA: Segurança de rede': 10750,'DIPLOMA: Engenharia': 12500}
    while in_licencas:
        limpar()
        centralizando_colorido(VERDE,'LICENÇAS','^')
        for i,(nome,preco) in enumerate(licencas.items(),start=1):
            if nome not in jogador.licenças:
                print(f'| [{i}]- {nome}: {AMARELO}${preco:,.2f}{RESET}')
            else:
                print(f'| [{i}]- {nome}: {VERDE}[COMRPADO]{RESET}')
        print(70*f'{AZUL}-{RESET}')
        li_op = input('[enter/sair]: ').strip()
        if li_op == '':
            in_licencas = False
            break
        elif li_op.isdigit():
            idx = int(li_op) - 1
            if idx >= 0 and idx < len(list(licencas)):
                item_escolhido,valor_item = list(licencas.items())[idx]
                if item_escolhido in jogador.licenças:
                    print(f'{AMARELO}VOCÊ JÁ POSSUI ESTE ITEM{RESET}')
                    sleep(2)
                else:
                    print(f'Você deseja comprar "{item_escolhido}" por {AMARELO}${valor_item:,.2f}{RESET}')
                    confirmar = input('[S/N]: ').lower().strip()
                    if confirmar == 's':
                        if pagamento(valor_item):
                            jogador.licenças.append(item_escolhido)
                            print(f'{AZUL}COMPRA FEITA{RESET}')
                            salvar_dados('jogador')
                            sleep(3)
                        else:
                            print(f'{VERMELHO}SEM DINHEIRO{RESET}')
                            sleep(3)

# DEFS PARA JOGOS/MINIGAMES:
# minigames iniciais, e desbloqueados pelas licenças/itens:

#-INICIAL:
def caixa(): 
    on_caixa = True
    numero_compra = 0
    bonus = 0
    while on_caixa:
        basePorProduto = 15
        quantia_para_ganhar = 0
        itens_possiveis = [
        # Hortifrúti
        'banana', 'maça', 'tomate', 'cebola', 'batata', 'alface', 'cenoura',

        # Mercearia e Alimentos Básicos
        'arroz', 'feijao', 'macarrao', 'azeite de oliva', 'oleo de soja', 
        'açucar', 'sal', 'cafe', 'farinha de trigo', 'molho de tomate',

        # Carnes e Frios
        'peito de frango', 'carne moida', 'bife de alcatra', 'presunto', 'queijo muçarela',

        # Laticínios e Geladeira
        'leite integral', 'manteiga', 'iogurte natural', 'creme de leite', 'requeijao', 'ovos',

        # Padaria e Sobremesas
        'pao de forma', 'biscoito recheado', 'chocolate em barra', 'gelatina',

        # Bebidas
        'refrigerante de cola', 'suco de uva', 'agua mineral', 'cerveja',

        # Higiene Pessoal
        'shampoo', 'condicionador', 'sabonete', 'creme dental', 'desodorante', 
        'papel higienico', 'fio dental',

        # Limpeza
        'detergente', 'sabao em po', 'amaciante', 'desinfetante', 
        'esponja de aço', 'agua sanitaria', 'saco de lixo'
        ]
        compra = choices(itens_possiveis,k=randint(1,6))
        game_play = True
        while game_play:
            limpar()
            if not compra:
                if bonus >= 5:
                    quantia_para_ganhar += uniform(150,250)
                    centralizando_colorido(VERDE,'BONUS','=')
                    bonus = 0
                print(f'Você ganhou {VERDE}${quantia_para_ganhar:,.2f}{RESET}')
                receber_dinheiro(quantia_para_ganhar)
                salvar_dados('jogador')
                input('[ENTER PARA CONTINUAR]')
                numero_compra += 1
                game_play = False
                bonus += 1
                break
            centralizando_colorido(AMARELO,'MERCADO','=')

            print(f'\nLISTA DE COMPRAS N-{numero_compra} -- PAGAMENTO: ${quantia_para_ganhar:,.2f} [enter/sair]')
            for item in compra:
                print(f'- {item}')
            passar = input(f'\n[passe o produto digitando o nome]: ').lower().strip()
            if passar in compra:
                compra.remove(passar)
                quantia_para_ganhar += (basePorProduto + uniform(1,10))
            elif passar == '':
                on_caixa = False
                game_play = False
                break
            else:
                print(f'{VERMELHO} ERRO {RESET}')
                sleep(2)

#--DESBLOQUEADOS PELAS LICENÇAS:
def mecânica():
    game_on = True
    peças = ['motor','vidro','roda','chassi','lanterna','amortecedor']
    frases_clientes = {
        'motor': [
            "Cara, meu carro começou a soltar uma fumaça preta estranha e o capô tá pelando de quente!",
            "Toda vez que eu tento dar a partida, faz um barulho de engasgo horroroso e o carro não liga por nada."
        ],
        'vidro': [
            "Levei uma pedrada na estrada ontem e ficou uma rachadura enorme bem na frente do meu rosto enquanto dirijo.",
            "A manivela da porta travou e agora a janela ficou totalmente aberta, não sobe de jeito nenhum."
        ],
        'roda': [
            "Passei num buraco absurdo na avenida e o pneu esvaziou na hora, acho que entortou tudo ali embaixo.",
            "O carro tá puxando muito para o lado esquerdo e sinto uma trepidação bizarra quando passo de 60 km/h."
        ],
        'chassi': [
            "Eu sofri uma batida forte de traseira e parece que a estrutura inteira do carro ficou meio torta, desalinhou tudo.",
            "O vistoriador do seguro disse que a numeração da base estrutural tá muito enferrujada e precisa trocar a peça de suporte."
        ],
        'lanterna': [
            "Tomei uma fechada ontem e o farol da frente ficou completamente estilhaçado, não consigo dirigir à noite.",
            "A lâmpada de ré queimou e a seta traseira direita parou de piscar, o painel tá me avisando o tempo todo."
        ],
        'amortecedor': [
            "O carro tá parecendo uma batedeira! Qualquer lombada ou irregularidade no asfalto faz o carro pular demais.",
            "Escuto um rangido horrível de ferro batendo seco toda vez que passo por uma valeta ou quebra-molas."
        ]
    }
    precisa_cliente = True
    sequencia_boa = 0
    while game_on:
        
        limpar()
        centralizando_colorido(VERMELHO,'MECÂNICA','=')
        if precisa_cliente:
            peça_correta = choice(peças)
            frase_do_cliente = choice(frases_clientes[peça_correta])
            precisa_cliente = False
            print(f'''                                                      

CLIENTE: {frase_do_cliente}

    ''')
        linha_caracter()
        jogada = input('\n[1] Motor | [2] Vidro | [3] Roda | [4] Chassi | [5] Lanterna | [6] Amortecedor\n[enter/sair]: ').strip()
        if jogada == '':
            game_on = False
            break
        elif jogada.isdigit():
            idx = int(jogada) - 1
            if idx >= 0 and idx < len(peças):
                peça_escolhida = peças[idx]
                if peça_escolhida == peça_correta:
                    if sequencia_boa >= 10:
                        dinheiro_ganho = uniform(4000,8000)
                        centralizando_colorido(VERDE,'SEQUENCIA DE BOAS JOGADAS COMPLETA!','!')
                        sequencia_boa = 0
                    else:
                        dinheiro_ganho = uniform(1200,3000)
                        sequencia_boa += 1
                    print(f'{VERDE}CLIENTE: Muito Obrigado!{RESET}')
                    sleep(1.4)
                    print(f'VOCÊ GANHOU {AMARELO}${dinheiro_ganho:,.2f}{RESET}')
                    receber_dinheiro(dinheiro_ganho)
                    salvar_dados('jogador')
                    precisa_cliente = True
                    sleep(2)
                    limpar()
                else:
                    print(f'{VERMELHO}CLIENTE: Eu não preciso disso!{RESET}')
                    sleep(1.4)
                    chance = randint(1,25)
                    dinheiro_perdido = uniform(500,800)
                    if chance > 19:
                        print(f'VOCÊ PERDEU {AMARELO}${dinheiro_perdido:,.2f}{RESET}')
                        levar_multa(dinheiro_perdido)
                        salvar_dados('jogador')
                    else:
                        print(f'VOCÊ ERROU A ESCOLHA!')
                    sequencia_boa = 0
                    precisa_cliente = True
                    sleep(2)
                    limpar()

def segurança_rede():
    game_on = True
    caracteres = ['A','T','L','P','X','Q','S','5','1','3','7','9','2']
    intro = True
    mostrar_acertos = False
    grande_ataque = 0
    em_ataque = False
    chances = 3
    acertos = []
    ordem = 0
    ataque_atual = ['debug']
    while game_on:
        limpar()
        centralizando_colorido(AZUL,' SEGURANÇA ','|')
        print(f'DEFESAS RESTANTES: {chances}')
        if acertos == ataque_atual:
            if grande_ataque >= 10:
                valor_ganho = uniform(6000,9000)
                grande_ataque = 0
            else:
                valor_ganho = uniform(800,5000)
                grande_ataque += 1
            print('\n\nSITEMA PROTEGIDO'.center(70,' '))
            print(f'Você ganhou {AMARELO}${valor_ganho:,.2f} !{RESET} ')
            receber_dinheiro(valor_ganho)
            salvar_dados('jogador')
            input('[ENTER PARA CONTINUAR]')
            em_ataque = False
            mostrar_acertos = False
            intro = True
            ordem = 0
            chances = 3
            ataque_atual = ['debug']
            acertos = []
            continue
        elif chances == 0:
            if grande_ataque >= 10:
                valor_ganho = uniform(6000,9000)
                grande_ataque = 0
            else:
                valor_ganho = uniform(800,5000)
                grande_ataque += 0
            print('\n\nSITEMA HACKEADO'.center(70,' '))
            print(f'Você {VERMELHO}perdeu{RESET} {AMARELO}${valor_ganho:,.2f} !{RESET} ')
            levar_multa(valor_ganho)
            salvar_dados('jogador')
            input('[ENTER PARA CONTINUAR]')
            em_ataque = False
            mostrar_acertos = False
            intro = True
            ordem = 0
            chances = 3
            ataque_atual = ['debug']
            acertos = []
            continue
        if not em_ataque:
            if grande_ataque >= 10:
                tamanho_tarefa = randint(5,8)
                ataque_atual = []
            else:
                tamanho_tarefa = randint(3,5)
                ataque_atual = []
            for _ in range(tamanho_tarefa):
                alvo = choice(caracteres)
                ataque_atual.append(alvo)
            em_ataque = True
        print(70*f'{VERDE}-{RESET}')
        print('\n')
        if mostrar_acertos:
            for alvo in acertos:
                print(f'{VERDE}======[{alvo}]======{RESET}',end='')
        if intro:
            for alvo in ataque_atual:
                print(f'{VERMELHO}======[{alvo}]======{RESET}',end='',flush=True)
                sleep(2)
            intro = False
            continue
            
        defesa = input('\n\n[enter/sair]: ').strip().upper()
        
        if defesa == '':
            game_on = False
            break
        elif len(defesa) == 1:
            if defesa == ataque_atual[ordem]:
                acertos.append(defesa)
                mostrar_acertos = True
                ordem += 1
            else:
                print(f'{VERMELHO}ERROU!{RESET}')
                sleep(2)
                chances -= 1

def engenheiro():
    on_game = True
    manual = '''  
         INSTRUÇÕES PARA O ENGENHEIRO:
         -BARCA: AGUENTA: 8T MAX         | PASSA: 1 VEÍCULO
         -PONTE: AGUENTA: 18T NO TOTAL   | PASSA: 2 VEÍCULOS
         -TÚNEL: ALTURA MÁXIMA: 5 METROS | PASSA: 3 VEÍCULOS'''
    precisa_carreata = True
    peso_caminhao = [18,30,2,5,3] #ISTO É TONELADAS
    altura_caminhao = [2,7,10,5]
    carreata_atual = []
    ponte = {'aguenta':18,'peso_atual':0,'veículos':0}
    barca = {'aguenta':8,'peso_atual':0,'veículos':0}
    tunel = {'altura':5,'veículos':0}
    while on_game:
        limpar()
        centralizando_colorido(AMARELO,'CANTEIRO DE OBRAS','_')
        print()
        if precisa_carreata:
            quantidade_de_caminhao = randint(2,6)
            cont_pesados = 0 # <--- Contador espião de monstros de carga!
            cont_altos = 0 
            
            for _ in range(quantidade_de_caminhao):
                peso = choice(peso_caminhao)
                altura = choice(altura_caminhao)

                if cont_altos >= 1:
                    altura = choice([2,4,5])
                
                # SE O JOGO TENTAR GERAR MAIS UM PESADO, MAS JÁ TIVER 2 NA FILA:
                if peso in [18, 30] and cont_pesados >= 2:
                    peso = choice([2, 5, 3])
                    altura = choice([2,4,5]) 
                
                # Computa se o caminhão atual é pesado
                if peso in [18, 30]:
                    cont_pesados += 1
                
                # Sua trava do monstro de 30T continua firme aqui:
                if peso == 30 and altura > 4:
                    altura = 4

                if altura in [7,5,10]:
                    cont_altos += 1
                caminhao = {'peso':peso,'altura':altura,'destino': 'pendente'}
                carreata_atual.append(caminhao)
            precisa_carreata = False
        for i ,caminhão in enumerate(carreata_atual,start=1):  
            print(AMARELO)
            peso_atual = caminhão['peso']
            altura_atual = caminhão['altura']
            destino = caminhão['destino']
            print(f'CAMINHÃO [{i}]: PESO: {peso_atual} T | ALTURA: {altura_atual}M - DESTINO: {destino}')
        print(RESET)

        print('|GUIE CADA CAMINHÃO PARA UM CAMINHO VIÁVEL, SE PRECISAR DE AJUDA: [M] MANUAL |\n| [0] PARA ENCERRAR DIRECIONAMENTO E INICIAR A VIAGEM                        |')
        opc = input('[enter/sair]: ').strip().upper()
        if opc == '':
            on_game = False
            break
        elif opc == 'M':
            limpar()
            print(manual)
            print('--------------------[ENTER/SAIR]--------------------'.center(70,' '))
            input()
        elif opc.isdigit() and opc != '0':
            idx = int(opc) - 1
            if 0 <= idx < len(carreata_atual):
                in_escolha = True
                while in_escolha:
                    veiculo_escolhido = carreata_atual[idx]
                    limpar()
                    centralizando_colorido(AMARELO,'CANTEIRO DE OBRAS','_')  
                    print()
                    print(f'Você escolheu o caminhão [{idx + 1}]\nINFO: PESO: {veiculo_escolhido['peso']}T | ALTURA:{veiculo_escolhido['altura']}M\n')
                    opc = input('CAMINHOS| [1] PONTE [2] BARCA [3] TÚNEL|\n[enter/cancelar]: ').strip()
                    if opc == '':
                        in_escolha = False
                        break
                    if opc in ['1', '2', '3'] and veiculo_escolhido['destino'] != 'pendente':
                        if veiculo_escolhido['destino'] == 'ponte':
                            ponte['veículos'] -= 1
                            ponte['peso_atual'] -= veiculo_escolhido['peso']
                        elif veiculo_escolhido['destino'] == 'barca':
                            barca['veículos'] -= 1
                            barca['peso_atual'] -= veiculo_escolhido['peso']
                        elif veiculo_escolhido['destino'] == 'túnel':
                            tunel['veículos'] -= 1
                    if opc == '1':
                        if ponte['veículos'] < 2:
                            if veiculo_escolhido['destino'] != 'ponte':
                                veiculo_escolhido['destino'] = 'ponte'
                                ponte['veículos'] += 1
                                ponte['peso_atual'] += veiculo_escolhido['peso']
                                in_escolha = False
                                break
                            else:
                                print('ESTE CAMINHÃO JA ESTA NESTA ROTA')
                                sleep(2)
                        else:
                            print('Ponte já está no limite de veículos!')
                            sleep(2)
                    if opc == '2':
                        if barca['veículos'] < 1:
                            if veiculo_escolhido['destino'] != 'barca':
                                veiculo_escolhido['destino'] = 'barca'
                                barca['veículos'] += 1
                                barca['peso_atual'] += veiculo_escolhido['peso']
                                in_escolha = False
                                break
                            else:
                                print('ESTE CAMINHÃO JA ESTA NESTA ROTA')
                                sleep(2)
                        else:
                            print('Barca já está no limite de veículos!')
                            sleep(2)
                    if opc == '3':
                        if tunel['veículos'] < 3:
                            if veiculo_escolhido['destino'] != 'túnel':
                                veiculo_escolhido['destino'] = 'túnel'
                                tunel['veículos'] += 1
                                in_escolha = False
                                break
                            else:
                                print('ESTE CAMINHÃO JA ESTA NESTA ROTA')
                                sleep(2)
                        else:
                            print('Túnel já está no limite de veículos!')
                            sleep(2)
        elif opc == '0':
            flag_qualquer = False
            resultado = []
            valor = 0
            for caminhão in carreata_atual:
                if caminhão['destino'] == 'pendente':
                    print(f'{VERMELHO}HÁ CAMINHÕES SEM INSTRUÇÕES AINDA!{RESET}')
                    sleep(3)
                    flag_qualquer = True
                    break
            if flag_qualquer:
                continue
            limpar()
            print('\n\nEXECUTANDO COMANDO...')
            sleep(4)
            limpar()
            centralizando_colorido(RESET,'RESULTADO','.')
            print()
            for caminhão in carreata_atual:
                if caminhão['destino'] == 'ponte':
                    if ponte['peso_atual'] > ponte['aguenta']:
                        resultado.append(f'{VERMELHO}A PONTE QUEBROU{RESET}')
                        valor -= uniform(6000,10000)
                    else:
                        resultado.append(f'{VERDE}VIAGEM COMPLETA{RESET}')
                        valor += uniform(8000,11000)
                elif caminhão['destino'] == 'barca':
                    if barca['peso_atual'] > barca['aguenta']:
                        resultado.append(f'{VERMELHO}A BARCA AFUNDOU{RESET}')
                        valor -= uniform(900,5000)
                    else:
                        resultado.append(f'{VERDE}VIAGEM COMPLETA{RESET}')
                        valor += uniform(7000,9000)
                elif caminhão['destino'] == 'túnel':
                    if caminhão['altura'] > tunel['altura']:
                        resultado.append(f'{VERMELHO}O CAMINHÃO NÃO PASSOU PELO TÚNEL{RESET}')
                        valor -= uniform(900,2000)
                    else:
                        resultado.append(f'{VERDE}VIAGEM COMPLETA{RESET}')
                        valor += uniform(3000,5000)
            for i,info in enumerate(resultado,start=1):
                print(f'CAMINHÃO [{i}]: {info}')
            print()
            if valor > 0 and not any(VERMELHO in frase for frase in resultado):
                print(f"{VERDE}INCRÍVEL! NENHUM CAMINHÃO SOFREU PERDAS OU DANOS!\nO valor ganho foi de ${valor:,.2f} !{RESET}")
            elif valor > 0:
                print(f'{AMARELO}Entre mortos e feridos, salvaram-se QUASE todos... mas ainda assim teve o lucro de ${valor:,.2f}.{RESET}')
            else:
                print(f'{VERMELHO}QUE DESATRE! TUDO ACABADO! uma perda de ${valor:,.2f} !{RESET}') #ESTA MENSAGEM É PRA O PRINT QUE O GEMINI VAI LER, 'eu sei que vai aparecer $-12345 no valor, não tem problema...'
            if valor > 0:
                receber_dinheiro(valor)
            else:
                receber_dinheiro(valor)
            salvar_dados('jogador')
            print('[ENTER/CONTINUAR]'.center(70,' '))
            carreata_atual = []
            precisa_carreata = True
            ponte = {'aguenta':18,'peso_atual':0,'veículos':0}
            barca = {'aguenta':8,'peso_atual':0,'veículos':0}
            tunel = {'altura':5,'veículos':0}
            input()

def tecnico():
    on_game = True
    precisa_bug = True
    corpo_codigo = ['1','0']
    bugs_possiveis = ['2','4','<','P','X','7','Q']
    while on_game:
        limpar()
        centralizando_colorido(AZUL,'T-I','~')
        print('ACHE A POSIÇÃO DOS BUGS: ')
        if precisa_bug:
            tamanho_corpo = randint(5,10)
            caracter_corpo = choice(corpo_codigo)
            lista_texto = [caracter_corpo] * tamanho_corpo
            bug_da_vez = choice(bugs_possiveis)
            posicao_aleatoria = randint(0,tamanho_corpo - 1)
            lista_texto[posicao_aleatoria] = bug_da_vez
            texto_exibido = "".join(lista_texto)
            precisa_bug = False
        print(VERMELHO)
        for idx in range(tamanho_corpo):
            print(idx+1,end='',flush=True)
        print(RESET)
        print(texto_exibido)

        pos = input('[enter/sair]: ').strip()
        if pos == '':
            on_game = False
            break
        elif pos.isdigit():
            idx = int(pos) - 1
            if idx >= 0 and idx < len(texto_exibido):
                if texto_exibido[idx] == bug_da_vez:
                    limpar()
                    valor_ganho = uniform(500,700)
                    print(f'\n{VERDE}VOCÊ ACHOU O BUG | VALOR DO SERVIÇO ${valor_ganho:,.2f}')
                    receber_dinheiro(valor_ganho)
                    salvar_dados('jogador')
                    input('[ENTER/CONTINUAR]')
                    precisa_bug = True
                else:
                    limpar()
                    valor_perdido = uniform(500,700)
                    print(f'\n{VERMELHO}VOCÊ NÃO ACHOU O BUG | VALOR DA MULTA ${valor_perdido:,.2f}')
                    levar_multa(valor_perdido)
                    salvar_dados('jogador')
                    input('[ENTER/CONTINUAR]')
                    precisa_bug = True

#--DESBLOQUEADOS PELOS ITENS COMPRADOS:
def BITINHOS_COINS():
    on_game = True
    gpus = {
    # --- LINHA ULTRA ENTRADA / RETRO ---
    "Vintage Retro GTX 980 4GB": {"valor": 950, "poder_grafico": 5},
    "Vintage Retro GTX 980 8GB": {"valor": 1500, "poder_grafico": 8},
    "Vintage Retro GTX 980 16GB": {"valor": 2400, "poder_grafico": 12},

    # --- LINHA GTX ECONÔMICA ---
    "NVIDIA GTX 1660 Super 4GB": {"valor": 1800, "poder_grafico": 6},
    "NVIDIA GTX 1660 Super 8GB": {"valor": 2900, "poder_grafico": 11},
    "NVIDIA GTX 1660 Super 16GB": {"valor": 4200, "poder_grafico": 15},

    # --- LINHA INTERMEDIÁRIA RTX ---
    "NVIDIA RTX 3060 OC 4GB": {"valor": 3800, "poder_grafico": 10},
    "NVIDIA RTX 3060 OC 8GB": {"valor": 5500, "poder_grafico": 14},
    "NVIDIA RTX 3060 OC 16GB": {"valor": 8900, "poder_grafico": 18},

    # --- LINHA HIGH-END INTERMEDIÁRIA ---
    "NVIDIA RTX 4070 Super 4GB": {"valor": 6500, "poder_grafico": 15},
    "NVIDIA RTX 4070 Super 8GB": {"valor": 9000, "poder_grafico": 19},
    "NVIDIA RTX 4070 Super 16GB": {"valor": 14500, "poder_grafico": 24},

    # --- TOPO DE LINHA MUNDIAL ---
    "NVIDIA RTX 5090 Ti 24GB": {"valor": 15000, "poder_grafico": 50},
    "NVIDIA RTX 5090 Ti 38GB": {"valor": 28000, "poder_grafico": 66},
    "NVIDIA RTX 5090 Ti 56GB": {"valor": 45000, "poder_grafico": 90}
}
    gabinetes = {
    # --- MODELOS DOMÉSTICOS (Para PC normal ou Dual-GPU) ---
    "Viper Mini Cube": {"limite_gpus": 1, "valor": 350},
    "Nzxt H5 Flow Edition": {"limite_gpus": 2, "valor": 750},
    "Lian Li O11 Dynamic XL": {"limite_gpus": 3, "valor": 4200},
    "Corsair Obsidian 1000D": {"limite_gpus": 4, "valor": 5800},

    # --- RIGS DE MINERAÇÃO / SERVIDORES INTERMEDIÁRIOS ---
    "CryptoRig OpenFrame X6": {"limite_gpus": 6, "valor": 21000},
    "MiningKing Steel Frame X8": {"limite_gpus": 8, "valor": 35000},
    "ServerRack Pro 12-Slot": {"limite_gpus": 12, "valor": 89000},

    # --- MONSTROS HIGH-END (O extremo do jogo) ---
    "MegaRig Overlord 20": {"limite_gpus": 20, "valor": 185000},
    "Quantum Server Nest 24": {"limite_gpus": 24, "valor": 290000},
    "DataCenter Titan 30": {"limite_gpus": 30, "valor": 550000} # O BEM MÁXIMO!
}
    
    inv_hardware_default ={
        'gabinetes': [],
        'gpus': [],
        'gabinete':{},
        'moedas':{}}
    
    
    
    while on_game:
        inv_hardware = carregar_dados('hardware',inv_hardware_default)
        limpar()
        centralizando_colorido(VERDE,f'{AMARELO}BITINHO COIN{VERDE}','$',80)
        print(f'GABINETE ATUAL: {'Nenhum' if not inv_hardware['gabinete'] else inv_hardware['gabinete']['nome']}\nQNT.GPUs: {len(inv_hardware['gpus'])}x')
        linha_caracter()
        if not inv_hardware['moedas']:
            print()
            print('SEM MOEDAS'.center(70,'='))
            print()
        else:
            cotacao_moedas = {
                'BITINHOS COINS': 70_000_000,
                'LIBRHETER': 40_000,
                'CROUCH COIN': 12_000,
                'K.O C.O.I.N': 8_000,
                'TRASH COIN': 50,
                'BOBO COIN': 5
            }

            for moeda, dados_da_moeda in inv_hardware['moedas'].items():
                quantidade = dados_da_moeda['valor']
                preco_unitario = cotacao_moedas.get(moeda, 0)
                
                # O valor convertido agora vai mudar dinamicamente linha por linha!
                valor_convertido = quantidade * preco_unitario
                
                print(f'[ {moeda} ] COLETADO: x{quantidade:,.4f} | VALOR: ${valor_convertido:,.2f}',flush=True)




        linha_caracter()
        opc = input('[1] LOJA HARDWARE [2] VENDER TUDO [3] GPUs LIGADAS\n[ENTER/AT.PÁGINA | 0/sair]: ').strip()
        if opc == '0':
            on_game = False
            break
        elif opc == '1':
            loja_on = True
            loja_tipo = gpus
            while loja_on:
                limpar()
                if loja_tipo == gpus:
                    centralizando_colorido(VERMELHO,f'{VERDE}PLACAS DE VÍDEO{VERMELHO}','~',218)
                    contador = 0
                    for i,gpu in enumerate(gpus,start=1):
                        poder = gpus[gpu]['poder_grafico']
                        valor = gpus[gpu]['valor']
                        texto_gpu = f'[{i}]-{gpu}: PODER {poder}p - VALOR:{AMARELO}${valor:,.2f}{RESET}'
                        # 2. Usa o :<55 para garantir que todo cartão ocupe exatamente 55 espaços antes da barra
                        if contador == 2:
                            print(f'{texto_gpu:<75} || ')  # Aqui não tem end='', ele pula a linha
                            contador = 0
                        else:
                            print(f'{texto_gpu:<75} || ', end='')  # Continua na mesma linha
                            contador += 1
                    
                    print(218*'-')
                    lol = input('[enter/sair | 0  = Trocar Sala]: ').strip().upper()
                    if lol == '':
                        loja_on = False
                        break
                    elif lol == '0':
                        loja_tipo = gabinetes
                        limpar()
                    elif lol.isdigit():
                        idx = int(lol) - 1
                        if idx >= 0 and idx < len(gpus):
                            placa = list(gpus)[idx]
                            preço_placa = gpus[placa]['valor']
                            poder_placa = gpus[placa]['poder_grafico']
                            if not inv_hardware['gabinete']:
                                print('Você não possui um gabinete para por a GPU...')
                                sleep(3)
                            elif inv_hardware['gabinete']['limite_gpus'] == len(inv_hardware['gpus']):
                                print('Você não possui espaço no gabinete para por a GPU !')
                                sleep(3)
                            else:
                                linha_caracter()
                                print(f'Você quer comprar a GPU: {placa} por ${preço_placa:,.2f} ? | [S/N]: ',end='')
                                compra = input().upper().strip()
                                if compra == 'S':
                                    if pagamento(preço_placa):
                                        print('compra feita')
                                        inv_hardware['gpus'].append({placa:{'valor':preço_placa,'poder_grafico':poder_placa}})
                                        salvar_dados('jogador')
                                        salvar_dados('hardware',inv_hardware)
                                        sleep(2)
                                    else:
                                        print('DINHEIRO INSUFICIENTE')
                                        sleep(2) 
                elif loja_tipo == gabinetes:
                    centralizando_colorido(AZUL,f'{AMARELO}GABINETES{AZUL}','~',79)
                    for i,gabinete in enumerate(gabinetes,start=1):
                        capacidade = gabinetes[gabinete]['limite_gpus'] 
                        valor = gabinetes[gabinete]['valor']   
                        if gabinete not in inv_hardware['gabinetes']:
                            print(f'[{i}]-{gabinete}: CAPACIDADE: {capacidade} GPUs | VALOR:{AMARELO}${valor:,.2f}{RESET}')
                        elif gabinete == inv_hardware['gabinete']['nome']:
                            print(f'[{i}]-{gabinete}: CAPACIDADE: {capacidade} GPUs | VALOR:{VERDE}[EQUIPADO]{RESET}')
                        else:
                            print(f'[{i}]-{gabinete}: CAPACIDADE: {capacidade} GPUs | VALOR:{AZUL}[EQUIPAR]{RESET}')
                        print('|',65*'-','|')
                    print(69*'-')
                    lol = input('[enter/sair | 0 = Trocar Sala]: ').strip().upper()
                    if lol == '':
                        loja_on = False
                        break         
                    elif lol == '0':
                        loja_tipo = gpus
                        limpar()
                    elif lol.isdigit():
                        idx = int(lol) - 1
                        if idx >= 0 and idx < len(gabinetes):
                            caixa = list(gabinetes)[idx]
                            preço_caixa = gabinetes[caixa]['valor']
                            armazenamento_caixa = gabinetes[caixa]['limite_gpus']
                            if caixa in inv_hardware['gabinetes']:
                                if caixa == inv_hardware['gabinete']['nome']:
                                    print('Você já está utilizando este gabinete')
                                    sleep(2)
                                    continue
                                print(f'Você deseja utilizar o gabinete: {caixa}? | [S/N]: ',end='')
                                troca = input().strip().upper()
                                if troca == 'S':
                                    if len(inv_hardware['gpus']) > armazenamento_caixa:
                                        print(f'O gabinete que está tentando equipar, não suporta as sua quantidade de {len(inv_hardware['gpus'])} GPUs.')
                                        sleep(5)
                                    else:
                                        print('Troca feita')
                                        inv_hardware['gabinete'] = {'nome': caixa, 'limite_gpus': armazenamento_caixa, 'valor': preço_caixa}
                                        salvar_dados('hardware',inv_hardware)
                                        sleep(3)
                            else:
                                linha_caracter()
                                print(f'Você quer comprar o gabinete: {caixa} por ${preço_caixa:,.2f} ? | [S/N]: ',end='')
                                compra = input().upper().strip()
                                if compra == 'S':
                                    if pagamento(preço_caixa):
                                        print('compra feita')
                                        inv_hardware['gabinetes'].append(caixa)
                                        if len(inv_hardware['gpus']) <= armazenamento_caixa:
                                            inv_hardware['gabinete'] = {'nome': caixa, 'limite_gpus': armazenamento_caixa, 'valor': preço_caixa}
                                        else:
                                            print('Devido a sua quantidade de GPUs ser maior que o limite deste gabinete, ele não será equipado.')
                                            sleep(3)
                                        salvar_dados('jogador')
                                        salvar_dados('hardware',inv_hardware)
                                        sleep(2)
                                    else:
                                        print('DINHEIRO INSUFICIENTE')
                                        sleep(2) 
        elif opc == '2':
            total_recebido = 0.0
            
            if 'moedas' in inv_hardware and inv_hardware['moedas']:
                for moeda, dados_da_moeda in inv_hardware['moedas'].items():
                    quantidade_minerada = dados_da_moeda['valor']
                    
                    if quantidade_minerada > 0:
                        # 2. Pega o preço daquela moeda e calcula o valor convertido em dólar
                        preco_unitario = cotacao_moedas.get(moeda, 0)
                        valor_convertido = quantidade_minerada * preco_unitario
                        
                        # 3. Agora sim acumula o dinheiro real na grana total
                        total_recebido += valor_convertido
                        

            if total_recebido > 0:
                linha_caracter()
                print(f'Você realmente deseja vender todas as suas moedas por ${total_recebido:,.2f}? | [S/N]: ', end='')
                confirmar = input().strip().upper()
                
                if confirmar == 'S':
                    receber_dinheiro(total_recebido)
                    print('Venda realizada com sucesso!')
                    for moeda, dados_da_moeda in inv_hardware['moedas'].items():
                        dados_da_moeda['valor'] = 0.0
                    salvar_dados('jogador')
                    salvar_dados('hardware', inv_hardware)
                    sleep(2)
                else:
                    print('Venda cancelada.')
                    sleep(2)
            else:
                linha_caracter()
                print('Você não possui moedas mineradas para vender no momento.')
                sleep(2)
        elif opc == '3':
            in_view = True
            while in_view:
                limpar()
                for i, item_gpu in enumerate(inv_hardware['gpus'], start=1):
                    nome_da_placa = list(item_gpu.keys())[0]
                    valor_venda = item_gpu[nome_da_placa]['valor'] // 2
                    print(f'[{i}]-{nome_da_placa}: Venda por {AMARELO}${valor_venda:,.2f}{RESET}')
                linha_caracter()

                pl = input('[enter/sair | ESCOLHA PARA VENDER]: ').strip()
                if pl == '':
                    in_view = False
                    break
                elif pl.isdigit():
                    idx = int(pl) - 1
                    if idx >= 0 and idx < len(inv_hardware['gpus']):
                        gpu_selecionada = inv_hardware['gpus'][idx]
                        nome_selecionado = list(gpu_selecionada.keys())[0]
                        dinheiro_retornado = gpu_selecionada[nome_selecionado]['valor'] // 2
                        
                        linha_caracter()
                        print(f'Você realmente quer vender a placa {nome_selecionado} por ${dinheiro_retornado:,.2f}? | [S/N]: ', end='')
                        confirmacao = input().upper().strip()
                        
                        if confirmacao == 'S':
                            inv_hardware['gpus'].pop(idx)
                            receber_dinheiro(dinheiro_retornado)
                            print('Venda concluída.')
                            salvar_dados('jogador')
                            salvar_dados('hardware', inv_hardware)
                            sleep(2)
                        else:
                            print('Venda cancelada.')
                            sleep(2)
batidas = 0
def mineiro_mina():
    global batidas
    on_game = True
    profundidade = 0
    achou = ''
    joias = [
        'Diamante Negro',
        'Diamante Azul',
        'Diamante Terra',
        'Esmeralda',
        'Rubi',
        'Safira',
        'Ouro',
        'Prata',
        'Cobre',
        'Carvão',
        'Nada'
    ]
    probabilidade = [
        0.01,  # Diamante Negro (1 em 10.000)
        0.03,  # Diamante Azul (3 em 10.000)
        0.06,  # Diamante Terra (6 em 10.000)
        0.10,  # Esmeralda (1 em 1.000)
        0.15,  # Rubi
        0.20,  # Safira
        0.25,  # Ouro
        0.30,  # Prata
        0.40,  # Cobre
        0.50,  # Carvão
        98.0   # Nada
    ]
    preço_joias = {
        'Diamante Negro': 950_000,
        'Diamante Azul': 300_000,
        'Diamante Terra': 150_000,
        'Esmeralda': 100_000,
        'Rubi': 40_000,
        'Safira': 50_000,
        'Ouro': 3_000,
        'Prata': 1000,
        'Cobre': 500,
        'Carvão': 200
    }
    while on_game:
        limpar()
        centralizando_colorido(AZUL,'CAVERNA',',')
        linha_caracter()
        print('APERTE [ENTER] PARA MINERAR'.center(70,' '))
        print()
        print(achou)
        print()
        linha_caracter()
        opc = input(f'PROFUNDIDADE: {profundidade}\n[S/SAIR]: ').strip().upper()
        if opc == 'S':
            on_game = False
            break
        elif opc == '':
            if batidas < 5:
                profundidade += 1
                batidas += 1
                sorteio = choices(joias, weights=probabilidade, k=1)
                joia = sorteio[0]
                if joia == 'Nada':
                    achou = f'Você achou Nada...'
                else:
                    valor = preço_joias[joia]
                    achou = f'Você achou {joia}! E conseguiu ${valor:,.2f}.'
                    receber_dinheiro(valor)
                    salvar_dados('jogador')
            else:
                limpar()
                for i in range(10,0,-1):
                    print(f'Você cansou... espere por {i}s',flush=True)
                    sleep(1)
                    limpar()
                batidas = 0

def investir():
    def investimento_normal():
        
        def criar_investimento_normal():
            nome_empresas = ["NovaTech", "AgroVale", "TransRápido", "Construtora Horizonte", "Solis Energia", "Vértice Soluções", "Mercado Central", "BioVida", "Nexus Sistemas", "Estrela do Sul", "Atlas Logística", "VerdeCampo", "Inova Saúde", "Prime Motors", "Alvorada Alimentos", "CyberGuard", "EcoMundo", "Aura Cosméticos", "Dinâmica Consultoria", "Ponte Alta Engenharia"]
            nome = choice(nome_empresas)

            buff_radar = 0

            if jogador.radar:
                buff_radar = uniform(0.04, 0.07)

            z = randint(1,10)

            if z < 2:
                custo = int(uniform(10_000, 30_000))
            elif z < 4:
                custo = int(uniform(32_000, 50_000))
            elif z < 6:
                custo = int(uniform(50_000, 500_000))
            elif z < 8:
                custo = int(uniform(500_000, 1_000_000))
            else:
                custo = int(uniform(17_000_000, 87_000_000))

            if custo < 30_000:
                lucro_mult = uniform(1.05, 1.25)
                chance = uniform(0.82, 0.92) + buff_radar  # Antes: 0.76 - 0.86
            elif custo < 60_000:
                lucro_mult = uniform(1.20, 1.45)
                chance = uniform(0.76, 0.85) + buff_radar  # Antes: 0.69 - 0.79
            elif custo < 80_000:
                lucro_mult = uniform(1.35, 1.65)
                chance = uniform(0.70, 0.79) + buff_radar  # Antes: 0.62 - 0.72
            elif custo < 1_000_000:
                lucro_mult = uniform(1.55, 1.90)
                chance = uniform(0.63, 0.72) + buff_radar  # Antes: 0.55 - 0.65
            elif custo < 10_000_000:
                lucro_mult = uniform(1.85, 2.25)
                chance = uniform(0.56, 0.65) + buff_radar  # Antes: 0.47 - 0.57
            elif custo < 22_000_000:
                lucro_mult = uniform(2.20, 2.65)
                chance = uniform(0.49, 0.58) + buff_radar  # Antes: 0.40 - 0.50
            elif custo < 32_000_000:
                lucro_mult = uniform(2.60, 3.10)
                chance = uniform(0.43, 0.52) + buff_radar  # Antes: 0.33 - 0.43
            elif custo < 49_000_000:
                lucro_mult = uniform(3.05, 3.60)
                chance = uniform(0.37, 0.45) + buff_radar  # Antes: 0.26 - 0.35
            elif custo < 60_000_000:
                lucro_mult = uniform(3.55, 4.10)
                chance = uniform(0.31, 0.39) + buff_radar  # Antes: 0.20 - 0.28
            elif custo < 80_000_000:
                lucro_mult = uniform(4.05, 4.55)
                chance = uniform(0.25, 0.33) + buff_radar  # Antes: 0.14 - 0.21
            else:
                lucro_mult = uniform(4.50, 5.00)
                chance = uniform(0.18, 0.26) + buff_radar  # Antes: 0.08 - 0.15 (e adicionei o buff_radar que faltava)


            return {
                'nome': nome,
                'custo': custo,
                'lucro_mult': lucro_mult,
                'chance': chance
            }


        
        
        

        in_normal = True
        lucro_adquirido = 0
        while in_normal:
            limpar()
            investimentos_normais = [criar_investimento_normal() for _ in range(4)]
            centralizando_colorido(AZUL, f' {VERDE}INVESTIMENTOS DE MERCADO (DINHEIRO){AZUL} ', '=')
            print(f'Saldo| CARTEIRA: {VERDE}${jogador.carteira:,.2f}{RESET} BANCO: {VERDE}{jogador.banco:,.2f}{RESET} {f'COFRE: {VERDE}{jogador.cofre:,.2f}{RESET}' if jogador.tem_cofre else ''}\n')

            if not investimentos_normais:
                print(f'{AMARELO}Nenhuma oportunidade de investimento disponível no momento.{RESET}')
                linha_caracter()
                input('[ENTER PARA VOLTAR]'.center(70, ' '))
                in_normal = False
                break

            for idx, inv in enumerate(investimentos_normais, start=1):
                lucro_estimado = inv['custo'] * inv['lucro_mult']
                print(f"[{idx}] {AZUL}{inv['nome']}{RESET}")
                print(f"    Custo: {VERMELHO}${inv['custo']:,.2f}{RESET} | Retorno esperado: {VERDE}${lucro_estimado:,.2f}{RESET} | Risco: {int((1 - inv['chance']) * 100)}%")
                print('-' * 70)
            linha_caracter(cor=VERDE)
            if lucro_adquirido == 0:
                situacion = f'{RESET}${lucro_adquirido:,.2f}{RESET}'
            elif lucro_adquirido > 0:
                situacion = f'{VERDE}${lucro_adquirido:,.2f}{RESET}'
            else:
                situacion = f'{VERMELHO}${lucro_adquirido:,.2f}{RESET}'
            print(f"LUCRO ATUAL: {situacion}")
            linha_caracter(cor=VERDE)

            opc = input('[enter/at.página | 0/sair]: ').strip()
            if opc == '0':
                in_normal = False
                break
            elif not opc.isdigit() or not (1 <= int(opc) <= len(investimentos_normais)):
                continue

            escolhido = investimentos_normais[int(opc) - 1]

            if not pagamento(escolhido['custo']):
                print(f'\n{VERMELHO}Saldo insuficiente para realizar esse aporte!{RESET}')
                input('[ENTER PARA CONTINUAR]'.center(70, ' '))
                continue
            else:        
                salvar_dados('jogador')
                limpar()
                print(f'Aplicando {VERDE}${escolhido['custo']:,.2f}{RESET} em {VERDE}{escolhido['nome']}{RESET}')
                sleep(2)
                print("Aguardando fechamento e balanço do mercado...")
                sleep(2.5)
                limpar()

                if random() < escolhido['chance']:
                    retorno_total = escolhido['custo'] * escolhido['lucro_mult']
                    print(f"{VERDE}SUCESSO NO NEGÓCIO!{RESET} O empreendimento prosperou.")
                    print(f"Retorno total depositado: {VERDE}${retorno_total:,.2f}{RESET}")
                    receber_dinheiro(retorno_total)
                    lucro_adquirido += retorno_total
                else:
                    print(f"{VERMELHO}O NEGÓCIO FRACASSOU!{RESET} A empresa fechou as portas.")
                    print(f"Você perdeu {VERMELHO}${escolhido['custo']:,.2f}{RESET} investidos.")
                    lucro_adquirido -= escolhido['custo']

                # Remove o investimento já realizado da lista atual
                salvar_dados('jogador')
                linha_caracter()
                input('[ENTER PARA CONTINUAR]'.center(70, ' '))
  
    def investimento_creditos():
        negocios = carregar_dados('empresa', save_negocios_default)
        limpar()
        if jogador.banco < -500_000 or all(v == 0 for v in negocios['reconhecimento_empresas'].values()):
            print('Você não está com base para poder entrar aqui.')
            sleep(2)
            return
        
    
        def criar_investimento_vip():
            projetos_vip = [
                "Plataforma Petrolífera Ártica", "Satélite de Mineração Orbital",
                "Frota Autônoma Transcontinental", "Usina de Fusão Nuclear Privada",
                "Complexo Petroquímico Offshore", "Rede Global de DataCenters",
                "Ferrovia Transoceânica de Carga", "Bioengenharia Agrícola Avançada"
            ]
            nome = choice(projetos_vip)

            buff_radar = 0

            if jogador.radar:
                buff_radar = uniform(0.04, 0.08)

            z = randint(1,10)
            if z < 2:
                creditos_req = int(uniform(100_000, 200_000))
            elif z < 5:
                creditos_req = int(uniform(210_000, 450_000))
            elif z < 7:
                creditos_req = int(uniform(500_000, 1_000_000))
            elif z < 9:
                creditos_req = int(uniform(1_000_000, 15_000_000))
            else:
                creditos_req = int(uniform(15_000_000, 1_000_000_000))

            if creditos_req < 500_000:
                chance = uniform(0.73, 0.83) + buff_radar  # Antes: 0.66 - 0.76
                multa_dinheiro = int(creditos_req * 0.4)
                perda_fama = randint(10, 20)
            elif creditos_req < 2_000_000:
                chance = uniform(0.65, 0.75) + buff_radar  # Antes: 0.57 - 0.67
                multa_dinheiro = int(creditos_req * 0.5)
                perda_fama = randint(25, 45)
            elif creditos_req < 10_000_000:
                chance = uniform(0.57, 0.67) + buff_radar  # Antes: 0.48 - 0.58
                multa_dinheiro = int(creditos_req * 0.6)
                perda_fama = randint(50, 80)
            elif creditos_req < 30_000_000:
                chance = uniform(0.49, 0.59) + buff_radar  # Antes: 0.39 - 0.49
                multa_dinheiro = int(creditos_req * 0.7)
                perda_fama = randint(90, 140)
            elif creditos_req < 60_000_000:
                chance = uniform(0.41, 0.51) + buff_radar  # Antes: 0.30 - 0.40
                multa_dinheiro = int(creditos_req * 0.8)
                perda_fama = randint(150, 220)
            elif creditos_req < 100_000_000:
                chance = uniform(0.32, 0.42) + buff_radar  # Antes: 0.21 - 0.31
                multa_dinheiro = int(creditos_req * 0.9)
                perda_fama = randint(250, 350)
            else:
                chance = uniform(0.22, 0.32) + buff_radar  # Antes: 0.12 - 0.22
                multa_dinheiro = int(creditos_req * 1.0)
                perda_fama = randint(400, 600)


            return {
                'nome': nome,
                'creditos_req': creditos_req,
                'chance': chance,
                'multa_dinheiro': multa_dinheiro,
                'perda_fama': perda_fama
            }

        in_vip = True
        lucro_adquirido = 0
        while in_vip:
            limpar()
            investimentos_vip = [criar_investimento_vip() for _ in range(4)]
            centralizando_colorido(AMARELO, f' {VERMELHO}OPERAÇÕES DE ALTO RISCO (CRÉDITOS){AMARELO} ', '=')
            print(f'Créditos disponíveis: {AZUL}$c{jogador.creditos:,.2f}{RESET}\n')

            if not investimentos_vip:
                print(f'{AMARELO}Nenhum projeto de investidores disponível no momento.{RESET}')
                linha_caracter()
                input('[ENTER PARA VOLTAR]'.center(70, ' '))
                in_vip = False
                break

            for idx, inv in enumerate(investimentos_vip, start=1):
                retorno_cred = inv['creditos_req'] * 1.5
                print(f"[{idx}] {AMARELO}{inv['nome']}{RESET}")
                print(f"    Aporte: {AZUL}$c{inv['creditos_req']:,.2f}{RESET} | Retorno (+50%): {VERDE}${retorno_cred:,.2f}{RESET}")
                print(f"    Penalidade em caso de erro: {VERMELHO}-${inv['multa_dinheiro']:,.2f} no banco{RESET} e {VERMELHO}-{inv['perda_fama']} de fama{RESET}")
                print(f"    CHANCE DE ERRO: {int((1 - inv['chance']) * 100)}%")
                print('-' * 70)

            linha_caracter(cor=AZUL)
            if lucro_adquirido == 0:
                situacion = f'{RESET}${lucro_adquirido:,.2f}{RESET}'
            elif lucro_adquirido > 0:
                situacion = f'{VERDE}${lucro_adquirido:,.2f}{RESET}'
            else:
                situacion = f'{VERMELHO}${lucro_adquirido:,.2f}{RESET}'
            print(f"LUCRO ATUAL: {situacion}")
            linha_caracter(cor=AZUL)

            opc = input('[enter/at.página | 0/sair]: ').strip()
            if opc == '0':
                in_vip = False
                break
            elif not opc.isdigit() or not (1 <= int(opc) <= len(investimentos_vip)):
                continue

            escolhido = investimentos_vip[int(opc) - 1]

            if jogador.creditos < escolhido['creditos_req']:
                print(f'\n{VERMELHO}Créditos insuficientes para assumir esse projeto!{RESET}')
                input('[ENTER PARA CONTINUAR]'.center(70, ' '))
                continue

            jogador.creditos -= escolhido['creditos_req']
            salvar_dados('jogador')

            limpar()
            print(f"Alocando {AZUL}$c{escolhido['creditos_req']:,.2f}{RESET} dos investidores em {AMARELO}{escolhido['nome']}{RESET}...")
            sleep(2)
            print("Executando operação de alto risco no mercado global...")
            sleep(2.5)
            limpar()

            if random() < escolhido['chance']:
                ganho_total = escolhido['creditos_req'] * 1.5
                print(f"{VERDE}OPERAÇÃO BEM-SUCEDIDA!{RESET}")
                print(f"Você recebeu o aporte de volta + 50% de lucro: {VERDE}${ganho_total:,.2f}{RESET}")
                receber_dinheiro(ganho_total)
                lucro_adquirido += ganho_total
            else:
                print(f"{VERMELHO}FALHA CRÍTICA NA OPERAÇÃO!{RESET} Você queimou o capital dos investidores.\n")
                print("Como deseja cobrir esse prejuízo com os investidores?")
                print(f" Pagar multa do próprio bolso: {VERMELHO}-${escolhido['multa_dinheiro']:,.2f} no banco{RESET}")
                print(f" Assumir a culpa no mercado:  {VERMELHO}-{escolhido['perda_fama']} pontos de fama{RESET}\n")

                while True:
                    escolha_penalidade = input("Escolha uma opção [1 ou 2]: ").strip()

                    if escolha_penalidade == '1':
                        levar_multa(escolhido['multa_dinheiro'])
                        salvar_dados('jogador')
                        print(f"\n{AMARELO}Você pagou ${escolhido['multa_dinheiro']:,.2f} pelo banco e manteve sua reputação intacta!{RESET}")
                        lucro_adquirido -= escolhido['multa_dinheiro']
                        break

                    elif escolha_penalidade == '2':
                        negocios = carregar_dados('empresa', save_negocios_default)
                        for empresa in negocios['reconhecimento_empresas']:
                            negocios['reconhecimento_empresas'][empresa] = max(0, negocios['reconhecimento_empresas'][empresa] - escolhido['perda_fama'])
                        salvar_dados('empresa', negocios)
                        print(f"\n{AMARELO}Seu dinheiro foi poupado, mas sua fama caiu -{escolhido['perda_fama']} pontos!{RESET}")
                        break

                    else:
                        print(f"{VERMELHO}Opção inválida! Digite 1 ou 2.{RESET}")

            salvar_dados('jogador')
            linha_caracter()
            input('[ENTER PARA CONTINUAR]'.center(70, ' '))

    def mostrar_fama():
        negocios = carregar_dados('empresa', save_negocios_default)
        in_fama =True
        while in_fama:
            limpar()
            centralizando_colorido(AZUL,f'{AMARELO} FAMA {AZUL}','-')
            linha_caracter(cor=AMARELO)
            print()
            for empresa,valor in negocios['reconhecimento_empresas'].items():
                print(f'EMPRESA: {empresa}: {valor}/1000')
                print(70*'-')
            print()
            linha_caracter(cor=AMARELO)
            esc = input('[ENTER/AT.PÁGINA | 0/SAIR]: ').strip()
            if esc == '0':
                in_fama =False
                break
    
    in_notebook = True
    while in_notebook:
        saldo_total = jogador.cofre + jogador.banco + jogador.carteira
        limpar()
        centralizando_colorido(AZUL, f' {VERDE}NOTEBOOK - TERMINAL FINANCEIRO{AZUL} ', '=')
        print(f'SALDO TOTAL: {VERDE}${saldo_total:,.2f}{RESET}  |  CRÉDITOS: {AZUL}$c{jogador.creditos:,.2f}{RESET}')
        linha_caracter(cor=AZUL)
        print()
        if jogador.radar:
            centralizando_colorido(AZUL,f'{VERDE}RADAR ATIVO{AZUL}','-')
        print('[1] Investimentos de Mercado (Usar Dinheiro Próprio)     [M] Ver status em áreas')
        print('[2] Projetos de Investidores (Usar Créditos - Retorno +50% / Risco de Multa e Fama)')
        print()
        linha_caracter(cor=AZUL)
        opc = input('[enter/sair]: ').strip().upper()

        if opc == '':
            in_notebook = False
            break
        elif opc == '1':
            investimento_normal()
        elif opc == '2':
            investimento_creditos()
        elif opc == 'M':
            mostrar_fama()

def UBER():
    def ketcene_viagem(duracao: int):
        if duracao <= 0:
            return

        frames = [
            "[o-o>          ]",
            "[  o-o>        ]",
            "[    o-o>      ]",
            "[      o-o>    ]",
            "[        o-o>  ]",
            "[          o-o>]"
        ]

        intervalo = 0.2
        passos = int(duracao / intervalo)

        print("Iniciando viagem...")
        for i in range(passos):
            frame_atual = frames[i % len(frames)]
            sys.stdout.write(f"\rViajando: {frame_atual}")
            sys.stdout.flush()
            sleep(intervalo)

        print("\nVoce chegou ao seu destino!")
        input('\n[ENTER]')
    in_game = True
    n_cliente = 1
    locais = ['Parque Central','Academia FF','Shopping','Mercado','Cidade (centro)','Área Urbana']
    boa_fama = 0
    precisa_corrida = True
    lvl_gasolina = 100
    valor_base_gasolina = 6.30
    while in_game:
        limpar()
        if precisa_corrida:
            atual_local = choice(locais)
            distancia = randint(1,80)
            if boa_fama > 0:
                valor = randint(5,10) + (distancia * 1.5) * boa_fama
            else:
                valor = randint(5,10) + (distancia * 1.5)
            tempo_rota = int((distancia // 1.5))
            custo_gasolina = distancia // 3
            valor_aproximado_custo_gas = custo_gasolina + randint(1,10)
            precisa_corrida = False
        if not 'CARTEIRA: B' in jogador.licenças:
            centralizando_colorido(VERMELHO,f'{RESET}| FALHA |{VERMELHO}')
            linha_caracter(cor=VERMELHO)
            print('Você precisa de ter uma carteira de habilitação primeiro\npara trabalhar no serviço da UBER.')
            linha_caracter(cor=VERMELHO)
            input('[enter/sair]').center(70,' ')
            in_game = False
            break
        
        centralizando_colorido(AZUL,f'{AMARELO}UBER: CLIENTE {n_cliente}{AZUL}','-')
        print(f'NOVA CHAMADA:\nDESTINO: {atual_local}\nKM: {distancia}  | TEMPO DE VIAGEM: {tempo_rota}s\nNÍVEL DE GASOLINA (ATUAL): {lvl_gasolina}%  / CUSTO APROXIMADO DE COMBUSTÍVEL: {valor_aproximado_custo_gas}%\nVALOR A RECEBER: ${valor:,.2f}')
        linha_caracter(cor=AZUL)
        navegar = input(f'BONUS DE BOA FAMA: {boa_fama}x | [ENTER/SAIR | [1] ACEITAR [2] RECUSAR [R] ABASTECER]: ').strip().upper()
        if navegar == '':
            in_game = False
            break
        elif navegar == '1':
            limpar()
            ketcene_viagem(tempo_rota)
            limpar()
            precisa_corrida = True
            if boa_fama < 10:
                boa_fama += 1
            lvl_gasolina -= custo_gasolina
            if lvl_gasolina <= 0:
                lvl_gasolina = 0
                perda = uniform(30,60)
                print(f'Seu carro faltou gasolina no meio do caminho, Você teve que pagar outro meio de trasnporte para o cliente no valor de ${perda:,.2f}... ')
                levar_multa(perda)
                if pagamento(630):
                    print('Você gastou $630,00 para encher o tanque.')
                else:
                    print('Seu tanque permanece vazio...')
                sleep(4)
            else:
                print(f'VIAGEM TRANQUILA. GANHOS DE ${valor:,.2f}')
                receber_dinheiro(valor)
                sleep(2)
            n_cliente += 1
        elif navegar == '2':
            limpar()
            if boa_fama > 0:
                boa_fama -= 1
                print(f'Você recusou a corrida, mas perdeu 1 ponto de boa fama, atualmente está em ( {boa_fama} )')
                sleep(2)
                precisa_corrida = True
            else:
                precisa_corrida = True
            n_cliente += 1
        elif navegar == 'R':
            if lvl_gasolina < 100:
                valor_abastecer = valor_base_gasolina * (100 - lvl_gasolina)
                limpar()
                centralizando_colorido(AZUL,f'{AMARELO}UBER: {VERMELHO}POSTO{AZUL}','-')
                print(f'VALOR PARA ABASTECER: ${valor_abastecer:,.2f}')
                gas = input('[1 | ABASTECER]: ').strip()
                if gas == '1':
                    if pagamento(valor_abastecer):
                        print('Carro com tanque cheio agora.')
                        sleep(2)
                        lvl_gasolina = 100
                    else:
                        print('SEM DINHEIRO')
                        sleep(2)
            else:
                print('NÃO PRECISA ABASTECER')
                sleep(2)
        salvar_dados('jogador')

def Tesouro():
    in_game = True
    while in_game:
        limpar()
        valor_cavar = uniform(400,500)
        print(f'É necessário comprar uma licença pra cavar\nVALOR ATUAL: ${valor_cavar:,.2f}')
        cavar = input('[ENTER/SAIR | [S] PAGAR]: ').strip().upper()
        if cavar == '':
            in_game = False
            break
        elif cavar == 'S':
            if pagamento(valor_cavar):
                salvar_dados('jogador')
                pass
            else:
                print('SEM DINHEIRO')
                sleep(2)
                in_game = False
                break
        else:
            in_game = False
            break
        valor_tesouro = uniform(5000,150000)
        pos_sorteada = randint(0,8)
        pos_possiveis = {'A1':None,'A2':None,'A3':None,'B1':None,'B2':None,'B3':None,'C1':None,'C2':None,'C3':None,}

        valendo = {}

        for idx,(pos,valor) in enumerate(pos_possiveis.items()):
            if idx == pos_sorteada:
                valendo[pos] = True
            else:
                valendo[pos] = None        
        limpar()
        centralizando_colorido(AMARELO,f'{VERDE}CAÇA AO TESOURO{AMARELO}','_')
        print('MAPA'.center(70,' '))
        print(
            '''                             A1 | A2 | A3
                             B1 | B2 | B3
                             C1 | C2 | C3'''
        )
        cavar = input('[enter/sair]: ').strip().upper()
        if cavar == '':
            in_game = False
            break
        else:
            try:
                
                if valendo[cavar]:
                    limpar()
                    print(f'EM CHEIO! ACHOU UM TESOURO COM VALOR DE ${valor_tesouro:,.2f}')
                    receber_dinheiro(valor_tesouro)
                    salvar_dados('jogador')
                    sleep(2)
                else:
                    limpar()
                    print(f'Não foi dessa vez... o tesouro estava na posição {list(valendo.keys())[pos_sorteada]}')
                    sleep(2)
            except (ValueError,IndexError,KeyError,TypeError):
                print('VALOR INVÁLIDO, CHANCE PERDIDA.')
                sleep(3)

def escritorio():
    in_game = True
    nome_bancos_possiveis = [f'{AZUL}VESTIDO BANK{RESET}',f'{AMARELO}IZÁU{RESET}',f'{AZUL}BOLA ECONÔMICA{RESET}',f'{VERMELHO}TANDANDÉ{RESET}',f'{VERDE}PAYLIQ{RESET}']
    precisa_caso = True
    n_cliente = 1
    while in_game:
        limpar()
        if precisa_caso:
            banco_cliente = choice(nome_bancos_possiveis)
            JUSTIÇA = choice([True,False])
            if JUSTIÇA:
                receita = uniform(500,82000)
                despesa = uniform(700,5000)
                relatado = receita - despesa
                cliente = {'receita':receita,'despesa':despesa,'relatado':relatado,'legitimo':JUSTIÇA}
            else:
                receita = uniform(500,82000)
                despesa = uniform(700,5000)
                relatado = receita - despesa + randint(100,8000)
                cliente = {'receita':receita,'despesa':despesa,'relatado':relatado,'legitimo':JUSTIÇA}
            precisa_caso = False
            n_cliente += 1
        centralizando_colorido(AMARELO,f'{AZUL}| CENTRO DE ANÁLISES |{AMARELO}','=')
        linha_caracter(cor=AMARELO)
        print(f'CLIENTE DO BANCO {banco_cliente} | Nº{n_cliente} |\nRECEITA: ${cliente['receita']:,.2f} | DESPESAS: ${cliente['despesa']:,.2f} | RELATADO: ${cliente['relatado']:,.2f}')
        linha_caracter(cor=AMARELO)
        esctr = input('[ENTER/SAIR | [1] MARCAR COMO LEGÍTIMO | [2] MARCAR COMO FRAUDE]: ').strip()
        if esctr == '':
            in_game = False
            break
        elif esctr == '1':
            limpar()
            if cliente['legitimo']:
                ganhos = uniform(6000,22000)
                centralizando_colorido(VERDE,f'{AMARELO}| ANÁLISE CORRETA |{VERDE}','=')
                linha_caracter(cor=VERDE)
                print(f'O cliente era válido. Ganhos: ${ganhos:,.2f}')
                receber_dinheiro(ganhos)
                sleep(2.4)
                precisa_caso = True
            else:
                perda = uniform(5000,15000)
                centralizando_colorido(AMARELO,f'{VERMELHO}| ANÁLISE ERRADA |{AMARELO}','=')
                linha_caracter(cor=VERDE)
                print(f'Você deixou uma fraude passar. Multa: ${perda:,.2f}')
                levar_multa(perda)
                sleep(2.4)
                precisa_caso = True
        elif esctr == '2':
            limpar()
            if not cliente['legitimo']:
                ganhos = uniform(6000,22000)
                centralizando_colorido(VERDE,f'{AMARELO}| ANÁLISE CORRETA |{VERDE}','=')
                linha_caracter(cor=VERDE)
                print(f'O cliente era uma fraude real. Ganhos: ${ganhos:,.2f}')
                receber_dinheiro(ganhos)
                sleep(2.4)
                precisa_caso = True
            else:
                perda = uniform(5000,15000)
                centralizando_colorido(AMARELO,f'{VERMELHO}| ANÁLISE ERRADA |{AMARELO}','=')
                linha_caracter(cor=VERDE)
                print(f'Você errou, o cliente era válido. Multa: ${perda:,.2f}')
                levar_multa(perda)
                sleep(2.4)
                precisa_caso = True
        salvar_dados('jogador')



        

# FUNCIONALIDADES AVANÇADAS:
def celular():
    internet = True
    while internet:
        limpar()
        centralizando_colorido(AMARELO,f'{AZUL}MENSAGENS{AMARELO}','*')
        
        if jogador.notifi:
            if jogador.viu_notifi == False:
                jogador.viu_notifi = True
                salvar_dados('jogador')
            for mensagem in jogador.notifi:
                print(mensagem)
                linha_caracter(cor=AZUL)
        else:
            print()
            centralizando_colorido(AMARELO,f'{VERMELHO}SEM NOTIFICAÇÕES{AMARELO}')
            print()
            linha_caracter(cor=AZUL)
        opc = input('[1] Limpar caixa de notificações\n[ENTER/SAIR]: ').strip()
        if opc == '':
            internet = False
            break
        elif opc == '1':
            if jogador.notifi:
                jogador.notifi = []
                salvar_dados('jogador')
            else:
                print('Não há mensagens!')
                sleep(2)

def prefeitura():
    def ket_cene(mensagem=True):
        limpar()
        print('Preenchendo Documentos...',end=' ',flush=True)
        sleep(2)
        print('Coletando Dados...',end=' ',flush=True)
        sleep(2)
        print('Imprimindo Comprovante...',end=' ',flush=True)
        sleep(3)
        limpar()
        print(f'{VERDE}PRONTO{RESET}'.center(111,' '),flush=True)
        sleep(2)
        linha_caracter('-',AZUL,vezes=111)
        if mensagem:
            print('*AO CRIAR UM CNPJ O IMPOSTO AUMENTARÁ, ESTEJA CIENTE QUE SERÁ CONSIDERADO COMO DONO DE EMPRESA A PARTIR DE AGORA*'.center(80,' '))
        input(f'\n{VERDE}[ENTER]{RESET}')

    in_prefeitura = True
    while in_prefeitura:
        limpar()
        if len(negocios['valor_contas']) >= 3:
            n = len(negocios['valor_contas'])
            condiçao = f'| {VERMELHO}[D] Contas ({n} Contas pendentes){RESET}'
        elif negocios['valor_contas']:
            n = len(negocios['valor_contas'])
            condiçao = f'| {AMARELO}[D] Contas ({n} Contas pendentes){RESET}'
        else:
            condiçao = f'| [D] Contas'
        
        centralizando_colorido(AMARELO,f'{AZUL}PREFEITURA{AMARELO}','^')
        print(70*'-',f'\nOlá Senhor(a): {jogador.nome}\n ')
        print(f'[1] ABRIR CNPJ: {'$100,000.00' if not jogador.cnpj else 'CRIADO'}',end='')
        if jogador.cnpj and not jogador.tem_cofre:
            print(f' | [C] Cofre: {AMARELO}$4.800.000,00{RESET}')
        elif jogador.tem_cofre:
            print(f' | [C] Cofre: {AZUL}COMPRADO{RESET}')
        else:
            print()
        linha_caracter(cor=AMARELO)
        print(f'CONFERIR GASTOS: [L] {f'{condiçao}' if jogador.cnpj else ''}')
        print(f'{70*'='}\n{f'[2] RADAR DE INVESTIMENTOS: {VERMELHO}INATIVO{RESET}' if 'Notebook' in jogador.inventario and not jogador.radar else f'[2] RADAR DE INVESTIMENTOS: {AZUL}ATIVO{RESET} TEMPO RESTANTE: {jogador.tempo_radar}' if jogador.radar else ''}')
        linha_caracter()
        prf_esc = input('[ENTER/SAIR]: ').lower().strip()
        if prf_esc == '':
            in_prefeitura = False
            break
        elif prf_esc == '1':
            if jogador.cnpj:
                print('Você Já criou seu CNPJ...')
                sleep(3)
            else:
                print('Você deseja criar seu CNPJ? [S/N]: ',end='')
                op = input().lower().strip()
                if op == 's':
                    if pagamento(100_000):
                        jogador.cnpj = True
                        salvar_dados('jogador')
                        ket_cene()
                    else:
                        print('Sem dinheiro...')
                        sleep(2)
        elif prf_esc == '2' and 'Notebook' in jogador.inventario:
            if jogador.radar:
                print(f'{VERDE} RADAR EM FUNCIONAMENTO {RESET}')
                sleep(2)
            else:
                in_radar_config = True
                dict_niveis_radar = {'1': {'tempo': 120,'valor': 70_000},'2': {'tempo': 220,'valor': 140_000},'3':{'tempo': 720,'valor': 390_000}}
                while in_radar_config:
                    limpar()
                    centralizando_colorido(AMARELO,f'{VERDE}-RADAR-{AMARELO}','=')
                    for i, (nivel,info) in enumerate(dict_niveis_radar.items(),start=1):
                        valor = info['valor']
                        tempo = info['tempo']
                        print(f'[{i}]-Nível: {nivel} | DURAÇÃO: {tempo}s | VALOR: ${valor:,.2f}')
                        linha_caracter()
                    linha_caracter('=',AMARELO)
                    print('*O RADAR MELHORA A APARIÇÃO DE INVESTIMENTOS MELHORES POR MENOS RISCO*'.center(70,' '))
                    opc = input('[ENTER/SAIR]: ').strip()
                    if opc == '':
                        in_radar_config = False
                        break
                    elif opc.isdigit():
                        try:
                            idx = int(opc) - 1
                            level,info = list(dict_niveis_radar.items())[idx]
                            valor = info['valor']
                            duração = info['tempo']
                            linha_caracter(cor=AMARELO)
                            print(f'Comprar RADAR LV {level} com duração de {duração} segundos por ${valor:,.2f}? | [S/N]: ',end='')
                            confirmar = input().strip().upper()
                            if confirmar == 'S':
                                if pagamento(valor):
                                    jogador.radar= True
                                    jogador.tempo_radar = duração
                                    linha_caracter(cor=AMARELO)
                                    print(f'{VERDE}RADAR ATIVO{RESET}')
                                    salvar_dados('jogador')
                                    sleep(3)
                                    in_radar_config = False
                                    break
                                else:
                                    linha_caracter(cor=AMARELO)
                                    print(f'{VERMELHO}DINHEIRO INSUFICIENTE{RESET}')
                                    sleep(2)
                        except (ValueError,IndexError):
                            linha_caracter(cor=AMARELO)
                            print(f'{VERMELHO}INVÁLIDO{RESET}')    
                            sleep(2)
        elif prf_esc == 'c' and jogador.cnpj and not jogador.tem_cofre:
            comprar_cofre = True
            valor = 4800000
            while comprar_cofre:
                limpar()
                centralizando_colorido(AZUL,rf'//{AMARELO}ADMINISTRAÇÃO{AZUL}\\','_')
                linha_caracter(cor=AZUL)
                print('"Possuir um cofre te garante poder guardar seu dinheiro sem\nter problemas com impostos ou multas diretas\nmas ele não irá render enquanto estiver aqui." - Arthur M.')
                linha_caracter(cor=AZUL)
                o = input(f'[1] COMPRAR COFRE: ${valor:,.2f} | [ENTER/SAIR]: ').strip()
                if o == '':
                    comprar_cofre = False
                    break
                elif o == '1':
                    if pagamento(valor):
                        ket_cene(mensagem=False)
                        comprar_cofre = False
                        jogador.tem_cofre = True
                        salvar_dados('jogador')
                        break
                    else:
                        print('Sem dinheiro.')
                        sleep(2)
        elif prf_esc == 'l':
            in_nota = True
            
            while in_nota:
                limpar()
                centralizando_colorido(AMARELO,f' {VERDE}TRANSFERENCIAS{AMARELO} ')
                if logs:
                    for info in logs:
                        print(info)
                else:
                    print()
                    centralizando_colorido(AMARELO,f' {AZUL}SEM MOVIMENTO AINDA{AMARELO} ')
                    print()
                linha_caracter('=',AMARELO)
                not_esc = input('[0/SAIR | ENTER/AT.PAGINA]: ').strip()
                if not_esc == '0':
                    in_nota =False
                    break
        elif prf_esc == 'd' and jogador.cnpj:
            in_contas = True
            while in_contas:
                limpar()
                centralizando_colorido(AMARELO,f'{RESET}- CONTAS -{AMARELO}')
                linha_caracter(cor=AMARELO)
                if not negocios['valor_contas']:
                    print()
                    centralizando_colorido(RESET,f'{VERDE}| SEM CONTAS |{RESET}',' ')
                    print()
                    input('[ENTER/SAIR]').center(70,' ')
                    in_contas = False
                    break
                else:
                    for i,(info,valor) in enumerate(negocios['valor_contas'].items(),start=1):
                        print(f'[{i}]-CONTA {info} | ${valor:,.2f}')
                        linha_caracter(cor=VERMELHO)
                    print()
                    linha_caracter(cor=AMARELO)
                    cont_opc = input('[enter/sair]: ').strip()
                    if cont_opc == '':
                        in_contas = False
                        break
                    elif cont_opc.isdigit():
                        idx = int(cont_opc) - 1
                        if idx >= 0 and idx < len(negocios['valor_contas']):
                            linha_caracter(cor=VERDE)
                            n,valor = list(negocios['valor_contas'].items())[idx]
                            print(f'PAGAR A CONTA {n} por ${valor:,.2f}? [S/N]: ',end='')
                            confirm = input().strip().lower()
                            if confirm == 's':
                                if pagamento(valor):
                                    print(f'{VERDE}PAGAMENTO ACEITO{RESET}')
                                    negocios['cont_contas'].remove(n[5:])
                                    negocios['valor_contas'].pop(n)
                                    salvar_dados('empresa',negocios)
                                    sleep(3)
                                else:
                                    print(f'{VERMELHO}SEM SALDO{RESET}')
                                    sleep(3)
                        else:
                            linha_caracter(cor=VERMELHO)
                            print(f'{VERMELHO}VALOR INVÁLIDO{RESET}')
                
def main_negocios():
    global negocios
    in_negocios = True
    def fazenda(): #FEITO
        in_game = True

        while in_game:
            fazenda_lv = negocios['Fazenda']['nivel']
            plantado_agora = negocios['Fazenda']['plantado_agora']
            epoca_mercado = negocios['Fazenda']['epoca_mercado']
            epoca_plantio = negocios['Fazenda']['epoca_plantio']
            acidente = negocios['Fazenda']['acidente']
            custo_upgrade = negocios['Fazenda']['upgrade_custo']
            estoque = negocios['Fazenda']['estoque_alimentos']
            limpar()
            centralizando_colorido(AMARELO,f'{RESET}AGRICULTURA{AMARELO}','=')
            linha_caracter('.')
            print(f'NÍVEL DA FAZENDA: {fazenda_lv if fazenda_lv < 10 else 'MAX'}      Plantando: {plantado_agora} | Alimentos em estoque: {len(estoque)}\nVENDA AUTOMÁTICA: {'Desativado' if not negocios['Fazenda']['venda_automatica'] else 'Ativado'} | Número para venda: {negocios['Fazenda']['numero_para_venda']} [V] Para configurar Venda automática\nAlimento em alta: {epoca_mercado}      Época de cultivo: {epoca_plantio}      Imprevisto Atual: {acidente}')
            linha_caracter()
            opc = input(f'{AMARELO}[1] Upgrade: {f'${custo_upgrade:,.2f}' if negocios['Fazenda']['nivel'] < 10 else 'MAX'}\n[2] Trocar Alimento plantado\n[3] Vender estoque de alimentos\n[ENTER/AT.PAGINA | 0/SAIR]: {RESET}').strip().upper()
            if opc == '1':
                linha_caracter()
                if fazenda_lv == 10:
                    print('A fazenda Está no nível máximo!')
                    sleep(2)
                    continue
                print(f'Deseja pagar {VERDE}${custo_upgrade:,.2f}{RESET} para Upgrade?\n[S/N]: ',end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(custo_upgrade):
                        print('Compra feita')
                        
                        negocios['Fazenda']['upgrade_custo'] += (custo_upgrade * 0.8)
                        negocios['Fazenda']['nivel'] += 1
                        salvar_dados('jogador')
                        salvar_dados('empresa',negocios)
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)
            elif opc == '2':
                linha_caracter()
                troca = input('[1]Trigo [2]Cevada [3]Uva [4]Batata [5]Algodão | [ENTER/CANCELAR]: ').strip()
                
                if troca in ['1', '2', '3', '4', '5']:
                    # CORREÇÃO: Altera direto no dicionário real
                    negocios['Fazenda']['acidente'] = 'nenhum' 
                    
                    # CORREÇÃO: Atualiza a planta direto no JSON/Dicionário
                    if troca == '1': negocios['Fazenda']['plantado_agora'] = 'Trigo'
                    elif troca == '2': negocios['Fazenda']['plantado_agora'] = 'Cevada'
                    elif troca == '3': negocios['Fazenda']['plantado_agora'] = 'Uva'
                    elif troca == '4': negocios['Fazenda']['plantado_agora'] = 'Batata'
                    elif troca == '5': negocios['Fazenda']['plantado_agora'] = 'Algodão'
                    
                    salvar_dados('empresa', negocios)
                else:
                    continue
            elif opc == '3':
                if estoque:
                    negocios['Fazenda']['acidente'] = 'nenhum'
                    ganho = 0  # Inicializa o contador de dinheiro
                    linha_caracter(caracter='-')
                    print(f'{AMARELO}--- COMPROVANTE DE VENDA ---{RESET}')
                    
                    for alimento_dict in estoque:
                        for nome_alimento, valor_lote in alimento_dict.items():
                            ganho += valor_lote
                            # Imprime um abaixo do outro com espaçamento fixo
                            print(f' • Lote de {nome_alimento:<8} -> Vendido por: {VERDE}${valor_lote:,.2f}{RESET}')
                    
                    linha_caracter(caracter='-')
                    print(f'VALOR TOTAL RECEBIDO: {VERDE}${ganho:,.2f}{RESET}')
                    linha_caracter(caracter='-')

                    if negocios['reconhecimento_empresas']['Fazenda'] < 1000:
                        negocios['reconhecimento_empresas']['Fazenda'] += randint(0,7)
                        if negocios['reconhecimento_empresas']['Fazenda'] > 1000:
                            negocios['reconhecimento_empresas']['Fazenda'] = 1000


                    negocios['Fazenda']['estoque_alimentos'] = []
                    salvar_dados('empresa', negocios)
                    
                    receber_dinheiro(ganho)
                    salvar_dados('jogador')
                    sleep(5)
                else:
                    print('Não há itens no estoque!')
                    sleep(3)
            elif opc == '0':
                in_game = False
                break
            elif opc == 'V':
                config = True
                while config:
                    limpar()
                    linha_caracter()
                    print(f'[1] ATIVAR/DESATIVAR VENDA AUTO. | STATUS: {'Desativado' if not negocios['Fazenda']['venda_automatica'] else 'Ativado'}\n[2] DEFINIR VALOR DE QTD DE ESTOQUE P/VENDA| STATUS: {negocios['Fazenda']['numero_para_venda']} Lote/s')
                    linha_caracter()
                    con = input('[ENTER/SAIR]: ').strip()
                    if con == '':
                        config = False
                        break
                    elif con == '1':
                        status_venda_auto = negocios['Fazenda']['venda_automatica']
                        if status_venda_auto:
                            negocios['Fazenda']['venda_automatica'] = False
                            salvar_dados('empresa', negocios)
                        else:
                            negocios['Fazenda']['venda_automatica'] = True
                            salvar_dados('empresa', negocios)
                    elif con == '2':
                        try:
                            valor = int(input('DEFINA VALOR: '))
                            if valor > 0:
                                negocios['Fazenda']['numero_para_venda'] = valor
                                salvar_dados('empresa', negocios)
                            else:
                                raise ValueError
                        except ValueError:
                            print('Valor não suportado')
                            sleep(2)

    def Transportadora(): #FEITO
        in_game = True

        while in_game:
            limpar()
            transport_lvl = negocios['Transportadora']['nivel']
            qnt_caminhao = negocios['Transportadora']['caminhoes']
            tamanho_garagem = negocios['Transportadora']['tamanho_garagem']
            acidente = negocios['Transportadora']['acidente']
            custo_upgrade = negocios['Transportadora']['upgrade_custo']
            seguro = negocios['Transportadora']['seguro']
            em_reparo = negocios['Transportadora']['em_reparo']



            centralizando_colorido(AZUL,f'{RESET}TRASNPORTE{AMARELO}','~')
            linha_caracter('´')
            print(f'NÍVEL DA TRASNPORTADORA: {transport_lvl}    TAMANHO DA FROTA: {qnt_caminhao} | Tamanho da garagem: {tamanho_garagem} | CAMINHÕES EM REPARO: {em_reparo if em_reparo < 1 else f'{VERMELHO}{em_reparo}{RESET}'} {f'| {VERDE}CAMINHÕES DO SEGURO ATIVOS{RESET}: {em_reparo}' if seguro and em_reparo > 0 else ''}\nINFO. ACIDENTE: {acidente}')
            linha_caracter()
            opc = input(f'{AMARELO}[1] Upgrade: {f'${custo_upgrade:,.2f}' if negocios['Transportadora']['nivel'] < 10 else 'MAX'}\n[2] Seguro | STATUS: {f'{VERMELHO}DESATIVADO{AMARELO}' if not seguro else f'{VERDE}ATIVADO{AMARELO}'}\n[3] Comprar caminhão  {'|  [4] CONSERTAR CAMINHÕES' if em_reparo > 0 and not seguro else ''}\n[ENTER/AT.PAGINA | 0/SAIR]: {RESET}').strip().upper()
            if opc == '0':
                in_game = False
                break
            elif opc == '1':
                linha_caracter()
                if transport_lvl == 10:
                    print('A Transportadora está no nível máximo!')
                    sleep(2)
                    continue
                print(f'Deseja pagar {VERDE}${custo_upgrade:,.2f}{RESET} para Upgrade?\n[S/N]: ',end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(custo_upgrade):
                        print('Compra feita')
                        
                        negocios['Transportadora']['upgrade_custo'] += (custo_upgrade * 0.89)
                        negocios['Transportadora']['nivel'] += 1
                        negocios['Transportadora']['tamanho_garagem'] += 3
                        salvar_dados('jogador')
                        salvar_dados('empresa',negocios)
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)
            elif opc == '2':
                config = True
                while config:
                    limpar()
                    seguro = negocios['Transportadora']['seguro']
                    linha_caracter()
                    print(f'[1] ASSINAR/CANCELAR SEGURO | STATUS: {f'{VERMELHO}DESATIVADO{RESET}' if not seguro else f'{VERDE}ATIVADO{RESET}'}')
                    print('\n*CONTRATO*: "Ao assinar o seguro ou cancelar, será cobrado uma taxa, mas irá evitar a perda de caminhões em possíveis acidentes.\nA empresa se compromete em fornecer novos caminhões por um valor que será cobrado em tempos.')
                    linha_caracter()
                    con = input('[ENTER/SAIR]: ').strip()
                    if con == '':
                        config = False
                        break
                    elif con == '1':
                        if not seguro:
                            confirm = input('Deseja assinar o seguro por $15.000,00? [S/N]: ').strip().upper()
                            if confirm == 'S':
                                if pagamento(15_000):
                                    print('CONTRATO ASSINADO')
                                    
                                    negocios['Transportadora']['seguro'] = True
                                    if negocios['Transportadora']['em_reparo'] > 0:
                                        negocios['Transportadora']['caminhoes'] += negocios['Transportadora']['em_reparo']
                                        negocios['Transportadora']['em_reparo'] = 0
                                    salvar_dados('empresa', negocios)
                                    salvar_dados('jogador')
                                    sleep(2)
                                else:
                                    print('Dinheiro insuficiente!')
                        else:
                            if em_reparo > 0:
                                print('O seguro está providenciando um caminhão reserva, não pode ser cancelado agora.')
                            else:
                                confirm = input('Deseja CANCELAR o seguro por $8.000,00? *em caso de falta de dinheiro será lhe cobrado uma multa fixa em sua conta bancária* [S/N]: ').strip().upper()
                                if confirm == 'S':
                                    if jogador.carteira >= 8_000:
                                        print('CONTRATO CANCELADO')
                                        jogador.carteira -= 8_000
                                        negocios['Transportadora']['seguro'] = False
                                        salvar_dados('empresa', negocios)
                                        salvar_dados('jogador')
                                        sleep(2)
                                    else:
                                        print('Dinheiro insuficiente!\nSerá adicionado uma multa ao seu banco.')
                                        levar_multa(8_000)
                                        negocios['Transportadora']['seguro'] = False
                                        salvar_dados('empresa', negocios)
                                        salvar_dados('jogador')
                                        sleep(4)
            elif opc == '3':
                if transport_lvl == 10 and tamanho_garagem == 30 and (qnt_caminhao + em_reparo) == 30:
                    print('Transportadora chegou ao nível máximo!')
                    sleep(2)
                else:
                    # Se ele não está no máximo absoluto, ele pode tentar comprar
                    linha_caracter()
                    if qnt_caminhao < tamanho_garagem:
                        # Evita que o preço seja $0 se o jogador tiver 0 caminhões
                        multiplicador_caminhoes = qnt_caminhao if qnt_caminhao > 0 else 1
                        
                        valor_tamanho_empresa = (transport_lvl * multiplicador_caminhoes) * 23_000 * 0.5
                        confirm = input(f'Deseja comprar um caminhão por ${valor_tamanho_empresa:,.2f} [S/N]: ').strip().upper()
                        
                        if confirm == 'S':
                            if pagamento(valor_tamanho_empresa):
                                print('CAMINHÃO ADICIONADO A FROTA')
                                negocios['Transportadora']['caminhoes'] += 1
                                salvar_dados('jogador')
                                salvar_dados('empresa', negocios)
                                sleep(2)
                            else:
                                print('SALDO INSUFICIENTE')
                                sleep(2)
                    else:
                        print('Não há espaço na garagem.')
                        sleep(2)
            elif opc == '4' and not seguro and em_reparo > 0:
                linha_caracter()
                valor_conscerto = 13000 * em_reparo
                print(f'VALOR DO CONSCERTO DE {em_reparo} CAMINHÕES: ${em_reparo:,.2f}\n\n[S/N]: ',end='')
                compra = input().strip().upper()
                if compra == 'S':
                    if pagamento(valor_conscerto):
                        print('PAGAMENTO REALIZADO')
                        negocios['Transportadora']['caminhoes'] += negocios['Transportadora']['em_reparo'] 
                        negocios['Transportadora']['em_reparo'] = 0
                        salvar_dados('jogador')
                        salvar_dados('empresa', negocios)
                        sleep(3)
                    else:
                        linha_caracter()
                        print('Dinheiro insuficiente')
    
    def Petrolifera(): #FEITO
        in_game = True
        while in_game:
            limpar()
            petro_lvl = negocios['Petrolifera']['nivel']
            barril_estoque = negocios['Petrolifera']['barris_estoque']
            acidente = negocios['Petrolifera']['acidente']
            up_custo = negocios['Petrolifera']['upgrade_custo']
            posse_bombas = negocios['Petrolifera']['bombas']

            ver_contrato_on = negocios['Petrolifera']['contrato']['contrato_ativo']
            multi_valor_contrato = negocios['Petrolifera']['contrato']['multiplicador_contrato']
            nome_contrato = negocios['Petrolifera']['contrato']['nome']
            tempo_restante_contrato = negocios['Petrolifera']['contrato']['tempo_restante']
            barris_para_venda = negocios['Petrolifera']['qnt_para_venda']
            ####################################################################################
            info_contrato = ''
            if ver_contrato_on:
                info_contrato = f'CONTRATO | NOME: {nome_contrato} | BUFF DE VENDA: {multi_valor_contrato}x | TEMPO RESTANTE: {tempo_restante_contrato}'
            else:
                ver_contrato_on = 'CONTRATO: Nenhum'
            centralizando_colorido(VERMELHO,f'{AMARELO}PETROLIFERA{VERMELHO}','_')
            linha_caracter('~')
            print(f'NÍVEL DA PETROLÍFERA: {petro_lvl}   QNT BARRIL: {barril_estoque} | VENDA AUTO: {barris_para_venda} BARRIS | BOMBAS ATIVAS: {posse_bombas}\nIMPREVISTO ATUAL: {acidente} | {info_contrato}')
            linha_caracter()
            opc = input(f'{VERMELHO}[1] Upgrade: {f'${up_custo:,.2f}' if negocios['Petrolifera']['nivel'] < 10 else 'MAX'}\n[2] CONFIGURAR VENDA AUTOMÁTICA\n[3] COMPRAR BOMBAS DE PETRÓLEO\n[4] CONTRATOS\n[ENTER/AT.PÁGINA | 0/SAIR]: {RESET}').strip()
            if opc == '1':
                linha_caracter()
                if petro_lvl == 0 and posse_bombas == 0:
                    print('Compre uma bomba extratora primeiro antes de melhorar a infraestrutura. ')
                    sleep(2)
                    continue
                if petro_lvl == 10:
                    print('A Petrolífera está no nível máximo!')
                    sleep(2)
                    continue
                print(f'Deseja pagar {VERDE}${up_custo:,.2f}{RESET} para Upgrade?\n[S/N]: ',end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(up_custo):
                        print('Compra feita')
                        negocios['Petrolifera']['upgrade_custo'] += (up_custo * 1.3)
                        negocios['Petrolifera']['nivel'] += 1
                        salvar_dados('jogador')
                        salvar_dados('empresa',negocios)
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)
            elif opc == '2':
                in_config = True
                while in_config:
                    barris_para_venda = negocios['Petrolifera']['qnt_para_venda']
                    limpar()
                    linha_caracter()
                    print(f'VALOR PARA VENDA AUTO. ATUAL: {barris_para_venda}')
                    linha_caracter()
                    opc = input('[1/EDITAR | ENTER/SAIR]: ').strip()
                    if opc == '1':
                        valor = input('DEFINA UM VALOR (10 - 1000): ').strip()
                        if valor.isdigit():
                            int_valor = int(valor)
                            if int_valor <= 1000 and int_valor >= 10:
                                print('VALOR ATUALIZADO')
                                negocios['Petrolifera']['qnt_para_venda'] = int_valor
                                salvar_dados('empresa',negocios)
                                sleep(2)
                            else:
                                print('Valor muito baixo ou alto.')
                                sleep(2)
                        else:
                            print(f'{VERMELHO}VALOR INVÁLIDO{RESET}')
                    elif opc == '':
                        in_config = False
                        break
            elif opc == '3':
                in_compra = True
                while in_compra:
                    petro_lvl = negocios['Petrolifera']['nivel']
                    posse_bombas = negocios['Petrolifera']['bombas']
                    valor_bomba = 80_000 * ((petro_lvl + 1) * (posse_bombas + 1) * 0.6)
                    limpar()
                    centralizando_colorido(AMARELO,f'BOMBAS HIDRÁULICAS','_')
                    print("'Ter mais bombas irá melhorar a produção,\nmas a quantidade que irão coletar \nirá depender do nível da infraestrutura.'- Técnico | Rodolfo Garcia.")
                    print(f'\n[1] {f'COMPRAR BOMBA: ${valor_bomba:,.2f}' if posse_bombas < 20 else 'COMPRAR BOMBA: MAX'}')
                    linha_caracter()
                    compra = input('[ENTER/SAIR]: ').strip()
                    if compra == '':
                        in_compra = False
                        break
                    elif compra == '1':
                        if posse_bombas == 10:
                            print('A Petrolífera está na capacidade máxima de bombas!')
                            sleep(3)
                            continue
                        print(f'Deseja pagar {VERDE}${valor_bomba:,.2f}{RESET} para instalar a bomba?\n[S/N]: ',end='')
                        confirmar = input().strip().upper()
                        if confirmar == 'S':
                            if pagamento(valor_bomba):
                                print('Compra feita')
                                negocios['Petrolifera']['bombas'] += 1
                                salvar_dados('jogador')
                                salvar_dados('empresa',negocios)
                                sleep(2)
                            else:
                                print('Dinheiro insuficiente!')
                                sleep(3)
            elif opc == '4':
                if petro_lvl < 1:
                    print('Sua Petrolífera não está recebendo contratos ainda.')
                    sleep(2)
                    continue
                menu_contrato = True
                while menu_contrato:
                    limpar()
                    centralizando_colorido(AMARELO,f'{AZUL}CONTRATOS{AMARELO}','¬')
                    if negocios['Petrolifera']['contrato']['contrato_ativo']:
                        c_atual = negocios['Petrolifera']['contrato']
                        print(f"{AMARELO}CONTRATO EM ANDAMENTO:{RESET} {c_atual['nome']}")
                        print(f"Multiplicador: {c_atual['multiplicador_contrato']}x | Tempo restante: {c_atual['tempo_restante']}s")
                        print('-' * 100)
                        input("\nPressione ENTER para voltar...")
                        menu_contrato = False
                        continue

                    for idx,contrato in enumerate(lista_contratos_petrol,start=1):
                        empresa = contrato['nome']
                        representante = contrato['representante']
                        multiplicador = contrato['multiplicador_contrato']
                        duração = contrato['tempo_restante']
                        info = contrato['info']
                        print(f'[{idx}] {empresa}')
                        print('-'*100)
                        print(f'REPRESENTANTE:{representante} OFERTA: {multiplicador}x por barril.\nDURAÇÃO DE CONTRATO: {duração}s\n{info}')
                        print('-'*100)
                        print()


                    escolha = input("\n[0/SAIR]: ").strip()

                    if escolha == '0':
                        menu_contrato = False
                    elif escolha.isdigit() and 1 <= int(escolha) <= len(lista_contratos_petrol):
                        escolhido = lista_contratos_petrol[int(escolha) - 1]
                        
                        # Grava o contrato escolhido no save
                        negocios['Petrolifera']['contrato'] = {
                            'contrato_ativo': True,
                            'multiplicador_contrato': escolhido['multiplicador_contrato'],
                            'nome': escolhido['nome'],
                            'tempo_restante': escolhido['tempo_restante']
                        }
                        salvar_dados('empresa', negocios)
                        
                        print(f"\n{AMARELO}Contrato fechado com {escolhido['nome']}!{RESET}")
                        sleep(1.5)
                        menu_contrato = False
            elif opc == '0':
                in_game = False
                break
            
    while in_negocios:
        limpar()
        centralizando_colorido(VERDE, f'{AMARELO}--NEGÓCIOS--{VERDE}', '$')
        linha_caracter(caracter=f'{VERDE}-{RESET}')
        
        # Correção visual: Olha para 'possui_empresas' para saber se exibe o preço ou não
        txt_fazenda = f"[1] Fazenda" if negocios['possui_empresas']['Fazenda'] else f"[1] Fazenda {AMARELO}${negocios['compra_inicial']['Fazenda']:,.2f}{RESET}"
        txt_transp = f"[2] Transportadora" if negocios['possui_empresas']['Transportadora'] else f"[2] Transportadora {AMARELO}${negocios['compra_inicial']['Transportadora']:,.2f}{RESET}"
        txt_petro = f"[3] Petrolifera" if negocios['possui_empresas']['Petrolifera'] else f"[3] Petrolifera {AMARELO}${negocios['compra_inicial']['Petrolifera']:,.2f}{RESET}"
        
        print(f"{txt_fazenda}\n{txt_transp}\n{txt_petro}\n")
        linha_caracter(caracter=f'{VERDE}-{RESET}')
        
        op = input('[ENTER/SAIR]: ').strip()
        
        if op == '':
            in_negocios = False
            break
            
        elif op == '1':
            # Se JÁ POSSUI, entra direto no menu da fazenda
            if negocios['possui_empresas']['Fazenda']:
                fazenda()
            else:
                # Se NÃO POSSUI, gerencia a tela de compra
                custo = negocios['compra_inicial']['Fazenda']
                print(f'Deseja comprar uma Fazenda por {AMARELO}${custo:,.2f}{RESET}? [S/N]: ', end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(custo):
                        negocios['possui_empresas']['Fazenda'] = True
                        negocios['Fazenda']['nivel'] = 1 # Já inicia no nível 1 ao comprar
                        salvar_dados('jogador')
                        salvar_dados('empresa', negocios)
                        print(f'{VERDE}Fazenda adquirida com sucesso!{RESET}')
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)
                        
        elif op == '2':
            if negocios['possui_empresas']['Transportadora']:
                Transportadora()
            else:
                custo = negocios['compra_inicial']['Transportadora']
                print(f'Deseja comprar uma Transportadora por {AMARELO}${custo:,.2f}{RESET}? [S/N]: ', end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(custo):
                        negocios['possui_empresas']['Transportadora'] = True
                        salvar_dados('jogador')
                        salvar_dados('empresa', negocios)
                        print(f'{VERDE}Transportadora adquirida com sucesso!{RESET}')
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)
                        
        elif op == '3':
            if negocios['possui_empresas']['Petrolifera']:
                Petrolifera()
                continue
            else:
                custo = negocios['compra_inicial']['Petrolifera']
                print(f'Deseja comprar uma Petrolifera por {AMARELO}${custo:,.2f}{RESET}? [S/N]: ', end='')
                confirmar = input().strip().upper()
                if confirmar == 'S':
                    if pagamento(custo):
                        negocios['possui_empresas']['Petrolifera'] = True
                        negocios['Petrolifera']['nivel'] = 0
                        salvar_dados('jogador')
                        salvar_dados('empresa', negocios)
                        print(f'{VERDE}Petrolífera adquirida com sucesso!{RESET}')
                        sleep(2)
                    else:
                        print('Dinheiro insuficiente!')
                        sleep(3)

def festa_menu():

    def ir_festa():
        frases_iniciais_possiveis = ['Pessoas se divertido pra todo lado...','Um local chique com uma fonte no centro...','Uma reunião séria, festejando aumento de lucro...']
        elogios = {'B': f'{VERDE}mediano{RESET}','A': f'{AZUL}bom{RESET}','S': f'{AMARELO}Grande{RESET}','Z': f'{VERMELHO}Lendário{RESET}'}
        codinome_areas = {'Fazenda':'Agricultura','Transportadora':'logística ','Petrolifera': 'Exploração de petróleo'}
        sorte_rank = {'B': 0.4 , 'A': 0.32 , 'S': 0.22 , 'Z': 0.11}
        frases_rejeiçao_roupa = ['Sua roupa não era agradável... Afastou o investidor','O investidor saiu fingindo não te ver...'
                                 ,'O investidor riu de sua roupa e foi embora','O investidor não quis nem olhar pra você quando viu sua roupa.']
        in_festa = True
        while in_festa:
            limpar()
            digitar(choice(frases_iniciais_possiveis),velocidade=0.08)
            sleep(1.4)
            chance = randint(1,100)
            if not chance > 53:
                digitar(f'{VERMELHO}Infelizmente, você não encontrou um investidor disposto a conversar...{RESET}')
                linha_caracter()
                input('[ENTER PARA CONTINUAR]'.center(70,' '))
                in_festa = False
                break
            else:
                investidor = gerar_investidor()
                if not investidor['fama'] == 0:
                    if jogador.status >= investidor['exigencia']: 
                        digitar(f'Você encontrou {investidor['nome']} na festa... Um investidor {elogios[investidor['rank']]} na área de {codinome_areas[investidor['area']]}')
                        sleep(3.2)
                        limpar()
                        centralizando_colorido(VERMELHO,'CONVERSA',' ')
                        sleep(2)
                        digitar(f'Conversas sobre {codinome_areas[investidor['area']]} vem e vão...')
                        digitar('risadas...')
                        sleep(3)
                        limpar()
                        if random() < sorte_rank[investidor['rank']]:
                            creditos_ganhos = int(investidor['patrimonio'] * uniform(0.15,0.38))
                            print(f'{investidor["nome"]} Aceitou fazer um investimento em você. E te entregou créditos')
                            linha_caracter()
                            print(f'{AZUL}$c{RESET}{creditos_ganhos:,.2f} {VERDE}RECEBIDOS{RESET}')
                            jogador.creditos += creditos_ganhos
                            salvar_dados('jogador')
                        else:
                            print(f'{investidor["nome"]} {VERMELHO}negou{RESET} fazer um investimento em você. E saiu de perto.')
                            linha_caracter()
                        input('[ENTER PARA CONTINUAR]'.center(70,' '))
                        in_festa = False
                        break
                    else:
                        digitar(f'{choice(frases_rejeiçao_roupa)}')
                        linha_caracter()
                        input('[ENTER PARA CONTINUAR]'.center(70,' '))
                        in_festa = False
                        break
                else:
                    digitar(f'Você encontrou {investidor['nome']}, mas essa pessoa não te conhece no ramo de {codinome_areas[investidor['area']]}\nEntão... não teve interesse em conversar.')
                    input('[ENTER PARA CONTINUAR]'.center(70,' '))
                    in_festa = False
                    break


    def montar_festa():
        # 1. Lista de locais e veículos de luxo (Ajuste os nomes exatos conforme a sua Loja Mundial!)
        imoveis_possiveis = {
            'Apartamento Comum': {'qtd_investidores': 1, 'mult_creditos': 0.25, 'custo_base': 50_000},
            'Mansão':            {'qtd_investidores': 2, 'mult_creditos': 0.35, 'custo_base': 250_000},
            'Iate':              {'qtd_investidores': 3, 'mult_creditos': 0.50, 'custo_base': 1_000_000},
            'Ilha Particular':   {'qtd_investidores': 5, 'mult_creditos': 0.75, 'custo_base': 3_000_000},
        }

        
        # Filtra quais imóveis o jogador já comprou e guarda no inventário
        locais_jogador = [nome for nome in imoveis_possiveis if nome in jogador.inventario]
        
        if not locais_jogador:
            limpar()
            digitar(f'{VERMELHO}Você não possui nenhum imóvel (Apartamento, Mansão ou Iate) para sediar uma festa!{RESET}')
            linha_caracter(vezes=len('Você não possui nenhum imóvel (Apartamento, Mansão ou Iate) para sediar uma festa!'))
            input('[ENTER PARA VOLTAR]'.center(70, ' '))
            return

        # 2. Escolha do local da festa
        limpar()
        centralizando_colorido(AMARELO, f' {VERDE}MONTAR SUA FESTA{AMARELO} ', '=')
        print('Escolha onde deseja sediar o evento:\n')
        
        for idx, nome_local in enumerate(locais_jogador, start=1):
            info = imoveis_possiveis[nome_local]
            print(f'[{idx}] {AZUL}{nome_local}{RESET} | Convidados: até {info["qtd_investidores"]} | Custo base: {VERDE}${info["custo_base"]:,.2f}{RESET}')
        
        linha_caracter()
        escolha_local = input('Escolha o número do local [enter/cancelar]: ').strip()
        if not escolha_local.isdigit() or not (1 <= int(escolha_local) <= len(locais_jogador)):
            return

        local_escolhido = locais_jogador[int(escolha_local) - 1]
        dados_local = imoveis_possiveis[local_escolhido]

        # 3. Escolha do adicional (Buffet e Entretenimento)
        limpar()
        centralizando_colorido(AMARELO, f' {VERDE}PACOTE DA FESTA ({local_escolhido.upper()}){AMARELO} ', '=')
        print('[1] Coquetel Simples      -> Adicional: $50,000.00   | Bônus: Padrão')
        print('[2] Open Bar & Buffet VIP -> Adicional: $300,000.00  | Bônus: +15% Sorte e +10% Créditos')
        print('[3] Gala Bilionária       -> Adicional: $1,500,000.00| Bônus: +30% Sorte e +25% Créditos')
        linha_caracter()
        
        pacotes = {
            '1': {'adicional': 50_000,    'bonus_sorte': 0.0,  'bonus_cred': 0.0},
            '2': {'adicional': 300_000,   'bonus_sorte': 0.15, 'bonus_cred': 0.10},
            '3': {'adicional': 1_500_000, 'bonus_sorte': 0.30, 'bonus_cred': 0.25},
        }
        
        opc_pacote = input('Escolha o pacote [1-3]: ').strip()
        if opc_pacote not in pacotes:
            return

        dados_pacote = pacotes[opc_pacote]
        custo_total = dados_local['custo_base'] + dados_pacote['adicional']

        # 4. Verifica veículos no inventário para somar bônus passivo de ostentação
        bonus_veiculo = 0.0
        if 'Helicóptero' in jogador.inventario:
            bonus_veiculo += 0.15
        if 'Carro Executivo' in jogador.inventario:
            bonus_veiculo += 0.08

        # 5. Confirmação e cobrança (na carteira, mantendo seu padrão!)
        limpar()
        print(f'Custo total da organização: {VERMELHO}${custo_total:,.2f}{RESET}')
        if bonus_veiculo > 0:
            print(f'{VERDE}Bônus de veículos de luxo ativo! (+{int(bonus_veiculo*100)}% de persuasão){RESET}')
        
        confirma = input('Confirmar e iniciar festa? [S/N]: ').strip().upper()
        if confirma != 'S':
            return

        if not pagamento(custo_total):
            digitar(f'{VERMELHO}Sem dinheiro vivo na carteira para pagar a organização!{RESET}')
            input('[ENTER PARA VOLTAR]'.center(70, ' '))
            return

        
        salvar_dados('jogador')

        # 6. Loop dos investidores convidados (Você é o anfitrião!)
        elogios = {'B': f'{VERDE}mediano{RESET}', 'A': f'{AZUL}bom{RESET}', 'S': f'{AMARELO}Grande{RESET}', 'Z': f'{VERMELHO}Lendário{RESET}'}
        codinome_areas = {'Fazenda': 'Agricultura', 'Transportadora': 'logística', 'Petrolifera': 'Exploração de petróleo'}
        sorte_base = {'B': 0.45, 'A': 0.35, 'S': 0.25, 'Z': 0.15}

        limpar()
        digitar(f'Sua festa no(a) {AZUL}{local_escolhido}{RESET} começou! Os convidados estão chegando...', velocidade=0.06)
        sleep(1.5)

        for i in range(1, dados_local['qtd_investidores'] + 1):
            limpar()
            print(f'--- CONVIDADO {i} DE {dados_local["qtd_investidores"]} ---')
            investidor = gerar_investidor()

            if investidor['fama'] == 0:
                digitar(f"{investidor['nome']} apareceu, mas não conhece seu trabalho em {codinome_areas[investidor['area']]} e foi pegar uma bebida.")
                sleep(2)
                continue

            # Como você é o dono da festa, a exigência de roupa cai pela metade (50%)!
            if jogador.status < (investidor['exigencia'] * 0.5):
                digitar(f"{investidor['nome']} olhou para a sua roupa e achou estranho o anfitrião estar vestido assim... Foi embora.")
                sleep(2)
                continue

            digitar(f"Você foi conversar com {investidor['nome']} (Investidor {elogios[investidor['rank']]} de {codinome_areas[investidor['area']]})...")
            sleep(2)
            digitar("Vocês brindam e discutem uma possível sociedade...")
            sleep(2.5)

            chance_final = sorte_base[investidor['rank']] + dados_pacote['bonus_sorte'] + bonus_veiculo
            
            if random() < chance_final:
                porcentagem_total = dados_local['mult_creditos'] + dados_pacote['bonus_cred']
                creditos_ganhos = int(investidor['patrimonio'] * porcentagem_total)
                
                print(f"\n{VERDE}SUCESSO!{RESET} {investidor['nome']} adorou sua festa e fechou um aporte!")
                print(f"{AZUL}$c{creditos_ganhos:,.2f}{RESET} {VERDE}RECEBIDOS!{RESET}")
                jogador.creditos += creditos_ganhos
                salvar_dados('jogador')
            else:
                print(f"\n{VERMELHO}NÃO DEU...{RESET} {investidor['nome']} elogiou a festa, mas disse que não vai investir hoje.")

            linha_caracter()
            input('[ENTER PARA O PRÓXIMO]'.center(70, ' '))

        limpar()
        digitar('A festa acabou! Todos os convidados foram embora.', velocidade=0.06)
        input('[ENTER PARA FINALIZAR]'.center(70, ' '))

    in_game = True
    while in_game:
        limpar()
        centralizando_colorido(AMARELO,f'  {VERMELHO}FESTAS{AMARELO}  ','!')
        linha_caracter(cor=VERDE)
        print()
        print('OPÇÕES: [1] IR A UMA FESTA  |  [2] MONTAR UMA FESTA')
        print()
        linha_caracter(cor=VERDE)
        opc = input('[enter/sair]: ').strip()
        if opc == '':
            in_game = False
            break
        elif opc == '1':
            linha_caracter()
            if jogador.roupa == 'trapos':
                print('Saia já daqui mendingo!')
                sleep(2)
                continue
            else:
                valor_ingresso = jogador.status * jogador.status / 3
                pague = input(f'O ingresso custa ${valor_ingresso:,.2f}.\n[S/N]: ').strip().upper()
                if pague == 'S':
                    if pagamento(valor_ingresso):
                        salvar_dados('jogador')
                        print('Seja bem vindo.')
                        sleep(3)
                        ir_festa()
                    else:
                        print('Sem dinheiro para o ingresso.')
                        sleep(2)
        elif opc == '2':
            montar_festa()




#ABAIXO: MENU PRINCIPAL- inicio do game
def menu_principal():
    while True:
        
        #PARTE PARA DEIXAR MAIS FÁCIL DE MANIPULAR CORES PARA O SÍMBULO DE NOTIFICAÇÃO:
        if not jogador.notifi:
            situação = '|¯¯V¯¯| EMAIL: [T]'
        elif jogador.notifi and  jogador.viu_notifi == False:
            Numero_mensagens = len(jogador.notifi)
            situação = f'{VERMELHO}|¯¯V¯¯| EMAIL: [T] | {Numero_mensagens} MENSAGEM!{RESET}'
        elif jogador.notifi and jogador.viu_notifi:
            Numero_mensagens = len(jogador.notifi)
            situação = f'{AMARELO}|¯¯V¯¯| EMAIL: [T] | {Numero_mensagens} MENSAGEM{RESET}'        

        limpar() 

        if passou_fome: # TELA SE O JOGADOR CHEGAR A 0% DE FOME.
            menu_hospital()

        largura = 93

        # 1. Cabeçalho amplo e status
        cor_banco = VERMELHO if jogador.banco < 0 else VERDE
        alerta_fome = f" {VERMELHO}PERIGO! FOME BAIXA! COMPRE COMIDA{RESET}" if jogador.fome <= 5 else ""

        centralizando_colorido(frase_centro=f'[ Casa de {jogador.nome} ]',dist=93)
        if update_disponivel:
            print(f"{AMARELO}>>> NOVA VERSÃO DISPONÍVEL (v{update_disponivel['versao']})! DIGITE [UP] PARA INSTALAR SOZINHO <<<{RESET}")

        print(f"STATUS: {AZUL}CARTEIRA{RESET}: {VERDE}${jogador.carteira:,.2f}{RESET} / {AZUL}BANCO{RESET}: {cor_banco}${jogador.banco:,.2f}{RESET}   STATUS: {obter_titulo_social()}")
        print(f"VESTIMENTA: {jogador.roupa}  |  FOME: {VERDE}{jogador.fome}%{RESET}{alerta_fome}")
        centralizando_colorido(frase_centro='[ RANKING [R] ]',dist=93)

        # Barra do celular e acessos especiais
        barra_topo = ["[P] Prefeitura"]
        if 'Telefone' in jogador.inventario:
            barra_topo.append(f"{situação}") # Aqui entra a sua notificação do celular!
        if jogador.cnpj:
            barra_topo.append("[N] Negócios | [F] Festa")

        print(" | ".join(barra_topo))
        print("-" * largura)

        # 2. Seção de Locais e Lojas (Sempre abertos em 3 colunas largas)
        locais = [
            "[G] Garagem", "[C] Comprar comida", "[B] Banco",
            "[I] Licenças", "[L] Loja mundial", "[LI] Loja de roupas"
        ]

        print("ATIVIDADES E LOCAIS:")
        for i in range(0, len(locais), 3):
            print("".join(item.ljust(28) for item in locais[i:i+3]))

        print() # Linha em branco para respirar e manter o visual amplo

        # 3. Trabalhos e Extras (Para adicionar no futuro, só bote 1 'if' aqui!)
        trabalhos = ["[M] Caixa"]
        if 'DIPLOMA: Mecânica' in jogador.licenças: trabalhos.append("[MC] Mecânica")
        if 'DIPLOMA: Segurança de rede' in jogador.licenças: trabalhos.append("[S] Segurança")
        if 'DIPLOMA: Engenharia' in jogador.licenças: trabalhos.append("[E] Engenheiro")
        if 'DIPLOMA: Técnico de T.I' in jogador.licenças: trabalhos.append("[TI] Técnico de T.I")
        if 'ARMARIO p/ mineração' in jogador.inventario: trabalhos.append("[BT] BITINHO COIN")
        if 'Picareta' in jogador.inventario: trabalhos.append("[D] Mineração na mina")
        if 'Notebook' in jogador.inventario: trabalhos.append("[V] Investimentos")
        if 'Carro popular' in jogador.inventario: trabalhos.append("[U] UBER")
        if 'Pá' in jogador.inventario: trabalhos.append("[CV] CAVAR")
        if 'Escritório' in jogador.inventario: trabalhos.append('[EC] Escritório')

        print("TRABALHOS E INVESTIMENTOS:")
        for i in range(0, len(trabalhos), 3):
            print("".join(item.ljust(28) for item in trabalhos[i:i+3]))
        print()
        print(' (X) CONFIGURAÇÃO '.center(93,'='))

        esc = input('>>> ').strip().upper() # ESCOLHA
        #OPÇÕES

        #CONFIG
        if esc == 'X':
            config()

        #LOCAIS
        elif esc == "B":
            banco()
        elif esc == 'C':
            comprar_marmita()
        elif esc == 'G':
            garagem()
        elif esc == 'L':
            resposta = barrar_divida()
            if resposta == '!':
                continue
            else:
                loja_itens()
        elif esc == 'LI':
            resposta = barrar_divida()
            if resposta == '!':
                continue
            else:
                loja_roupas()
        elif esc == 'I':
            resposta = barrar_divida()
            if resposta == '!':
                continue
            else:
                loja_licencas()

    #OPÇÕES AVANÇADAS:
        elif esc == 'T' and 'Telefone' in jogador.inventario:
            celular()
        elif esc == 'P':
            prefeitura()
        elif esc == 'N' and jogador.cnpj:
            main_negocios()
        elif esc == 'F' and jogador.cnpj:
            festa_menu()
    
        #--------------------#

        #JOGOS-aqui para baixo
        
        elif esc == 'M':
            caixa()
        elif esc == 'MC' and 'DIPLOMA: Mecânica' in jogador.licenças:
            mecânica()
        elif esc == 'S' and 'DIPLOMA: Segurança de rede' in jogador.licenças:
            segurança_rede()
        elif esc == 'E' and 'DIPLOMA: Engenharia' in jogador.licenças:
            engenheiro()
        elif esc == 'TI' and 'DIPLOMA: Técnico de T.I' in jogador.licenças:
            tecnico()
        #liberados por licenças
        
        #--------------------#
        
        #liberados por itens da loja
        elif esc == 'BT' and 'ARMARIO p/ mineração' in jogador.inventario:
            BITINHOS_COINS()
        elif esc == 'D' and 'Picareta' in jogador.inventario:
            mineiro_mina()
        elif esc == 'V' and 'Notebook' in jogador.inventario:
            investir()
        elif esc == 'U' and 'Carro popular' in jogador.inventario:
            UBER()
        elif esc == 'CV' and 'Pá' in jogador.inventario:  
            Tesouro()
        elif esc == 'EC' and 'Escritório' in jogador.inventario:
            escritorio()
        
        #ONLINE:
        elif esc == 'R':
            tela_ranking()
        elif esc == 'UP' and update_disponivel:
            limpar()
            print(f"{VERDE}NOVA ATUALIZAÇÃO: v{update_disponivel['versao']}{RESET}")
            print(f"Novidades: {update_disponivel.get('notas', '')}\n")
            conf = input("Deseja baixar e instalar agora? (Seus saves NÃO serão apagados) [S/N]: ").strip().upper()
            if conf == 'S':
                instalar_atualizacao(update_disponivel['link_zip'], nome_exe="LBGT2.exe")
        
        #não importa
        elif esc == codigo_money:
            jogador.carteira += 1000000000
            jogador.banco = 0
            if jogador.nome != 'Arthur R.S':
                jogador.bobao = True
                salvar_dados('jogador')

if __name__ == '__main__':
    musica_fundo = tocar_som(jogador.arquivo_som,0.3,-1)
    menu_principal()
