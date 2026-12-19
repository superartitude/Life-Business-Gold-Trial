# 💰 Life Business Gold Trial 2 

> **Um simulador empresarial, econômico e competitivo desenvolvido 100% em Python para terminal (CLI), com áudio multicamada, save criptografado na nuvem e Ranking Global em tempo real.**

---

## 🎮 Sobre o Jogo

Após conquistar o mundo no primeiro *Life Business Gold Trial* e perder tudo devido às letras miúdas do contrato, você recomeça do zero. Sem dinheiro, com dívidas e vestindo trapos, seu objetivo é construir um império financeiro do nada e alcançar o topo do **Ranking Global**.

### ✨ Principais Recursos
* **📈 Economia & Mercado Dinâmico:** Trabalhe em empregos iniciais, opere na bolsa de valores, minere e negocie criptomoedas (*Bitinho Coin*) ou abra suas próprias empresas (Fazenda, Transportadora, Petrolífera).
* **👔 Sistema de Status Social:** Suas roupas, acessórios e patrimônio definem como o mercado trata você — abrindo ou fechando portas para eventos exclusivos e investidores.
* **🌐 Online & Ranking Global (Top 10):** Compita em tempo real com outros jogadores pelo maior patrimônio e créditos acumulados.
* **🛡️ Integridade & Anti-Cheat:** Validação de progresso em nuvem e detecção automática de alterações indevidas.
* **🎵 Direção de Áudio & Imersão:** Introdução cinematográfica com trilha sonora ambientada, efeitos sonoros e suporte para o jogador adicionar suas próprias músicas na pasta `sons/`.
* **🔄 Auto-Updater Integrado:** O jogo verifica novas versões automaticamente e realiza a atualização sem apagar o progresso salvo localmente.

> **Nota sobre o código-fonte:** O arquivo `main.py` está disponível neste repositório apenas para leitura e demonstração da lógica do jogo. Os módulos auxiliares de persistência, conexão com o banco de dados em nuvem e recursos de áudio não são distribuídos em código aberto — para jogar, baixe o executável compilado na aba **[Releases](../../releases)**.

---

## 🛠️ Arquitetura & Tecnologias Utilizadas

Este projeto foi estruturado de forma modular para separar interface, persistência local, comunicação em rede e recursos de mídia:

* **Linguagem:** Python 3.13
* **Banco de Dados em Nuvem:** MongoDB Atlas (`pymongo`) para sincronização assíncrona de saves, controle administrativo remoto e placar global.
* **Persistência & Segurança:** Gravação atômica em JSON com camada própria de ofuscação e locks de concorrência (`threading.Lock`) para evitar *race conditions* entre múltiplas *threads* de fundo.
* **Áudio:** `pygame.mixer` para reprodução simultânea de trilha sonora e efeitos de notificação.
* **Compilação & Distribuição:** Transpilado para código C nativo via **Nuitka (`--standalone`)** para proteção do código-fonte e distribuição independente sem necessidade de instalar Python.

---

## 🚀 Como Jogar (Windows)

1. Acesse a aba **[Releases]** aqui no GitHub.
2. Baixe o arquivo **`Life_B_Gold_T_2.zip`** da versão mais recente.
3. Extraia a pasta em qualquer lugar do seu computador.
4. Execute o **`Life_B_Gold_T_2.exe`** e aproveite!

## ATENÇÃO

O jogo irá passar por diversas atualizações, então espere por mais funções, minigames, eventos e muito mais!

---

## 👨‍💻 Autor

Desenvolvido por **Arthur R.S**.
