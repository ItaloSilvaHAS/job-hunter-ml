# Agente Cacador de Oportunidades Inteligente

Um bot inteligente que realiza web scraping em sites de emprego, utiliza Machine Learning para classificar as oportunidades mais relevantes e envia alertas personalizados ao usuario.

![Screenshot do Terminal](Assets/image.png)

## Funcionalidades

- **Web Scraping Real**: Coleta vagas de emprego da API RemoteOK (vagas remotas internacionais)
- **Dados de Demonstracao**: Vagas brasileiras simuladas quando APIs estao indisponiveis
- **Machine Learning**: Classifica vagas por relevancia usando Naive Bayes (scikit-learn)
- **Alertas por E-mail**: Notifica sobre novas oportunidades via SMTP
- **Preferencias Personalizaveis**: Configure palavras-chave, localizacao, faixa salarial

## Estrutura do Projeto

```
.
├── main.py                 # Ponto de entrada principal (CLI interativo)
├── Assets/
│   └── image.png          # Screenshot do terminal
├── src/
│   ├── __init__.py        # Modulo do pacote
│   ├── scraper.py         # Web scraping (RemoteOK API + demo)
│   ├── preferences.py     # Gerenciamento de preferencias do usuario
│   ├── classifier.py      # Classificador ML com Naive Bayes
│   └── alerts.py          # Sistema de alertas por e-mail
├── config/
│   └── preferences.json   # Suas preferencias (gerado automaticamente)
├── data/
│   └── jobs.json          # Vagas coletadas (persistencia)
├── models/
│   └── job_classifier.pkl # Modelo ML treinado
├── requirements.txt       # Dependencias Python
└── .env.example           # Template de configuracao de e-mail
```

## Fontes de Dados

O agente busca vagas de:

1. **RemoteOK API** (padrao) - Vagas remotas internacionais de tecnologia
2. **Dados Demo** (fallback) - Vagas brasileiras simuladas quando a API falha

Para adicionar outras fontes, edite `src/scraper.py` e use o metodo `scrape_website()` com seletores CSS customizados.

---

## Como Executar no Seu PC (Linux Garuda Hyprland)

### Passo 1: Verificar/Instalar Python 3.11+

```bash
# Verificar versao do Python
python3 --version

# Se nao estiver instalado ou versao antiga:
sudo pacman -S python python-pip
```

### Passo 2: Baixar o Projeto

```bash
# Opcao 1: Clonar do Git
git clone <url-do-repositorio>
cd agente-oportunidades

# Opcao 2: Download manual
# Baixe e extraia os arquivos do projeto
```

### Passo 3: Criar Ambiente Virtual

```bash
# Criar ambiente virtual
python3 -m venv venv
```

### Passo 4: Ativar Ambiente Virtual

**Para Fish Shell (padrao no Garuda):**
```fish
source venv/bin/activate.fish
```

**Para Bash/Zsh:**
```bash
source venv/bin/activate
```

### Passo 5: Instalar Dependencias

```bash
# Dentro do ambiente virtual ativado:
pip install -r requirements.txt
```

**Alternativa sem ativar o venv:**
```bash
./venv/bin/pip install -r requirements.txt
```

### Passo 6: Configurar E-mail para Alertas (Opcional)

Para receber notificacoes por e-mail:

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar com seu editor preferido
nano .env
# ou: vim .env
# ou: code .env
```

**Para Gmail:**
1. Acesse: https://myaccount.google.com/apppasswords
2. Selecione "App" > "Outro" e nomeie "Agente Oportunidades"
3. Copie a senha de 16 caracteres gerada
4. Cole no arquivo `.env` em `SMTP_PASSWORD`

### Passo 7: Executar o Agente

**Com ambiente virtual ativado:**
```bash
python main.py        # Menu interativo
python main.py --run  # Execucao direta
```

**Sem ativar o ambiente virtual:**
```bash
./venv/bin/python main.py
./venv/bin/python main.py --run
```

---

## Uso do Menu Interativo

```
1. Buscar novas oportunidades  - Coleta e classifica vagas
2. Configurar preferencias     - Define palavras-chave, localizacao, salario
3. Ver preferencias atuais     - Mostra suas configuracoes
4. Treinar modelo ML           - Retreina o classificador
5. Testar envio de e-mail      - Verifica configuracao de alertas
6. Executar busca completa     - Busca + Classificacao + Alerta
0. Sair
```

## Personalizar Preferencias

Edite o arquivo `config/preferences.json` ou use a opcao 2 do menu:

```json
{
  "palavras_chave": ["python", "desenvolvedor", "machine learning", "dados"],
  "localizacoes": ["Sao Paulo", "Remoto"],
  "salario_minimo": 5000,
  "salario_maximo": 30000,
  "tipos_contrato": ["CLT", "PJ"],
  "aceita_remoto": true,
  "palavras_excluir": ["estagio"],
  "email_notificacao": "seu@email.com"
}
```

## Automatizar com Cron (Linux)

Para executar automaticamente a cada hora:

```bash
# Abrir crontab
crontab -e

# Adicionar (ajuste os caminhos para sua instalacao):
0 * * * * cd /home/seu-usuario/agente-oportunidades && /home/seu-usuario/agente-oportunidades/venv/bin/python main.py --run >> /tmp/agente.log 2>&1
```

## Adicionar Novos Sites

Para adicionar scraping de outros sites, use o metodo `scrape_website()` em `src/scraper.py`:

```python
# Exemplo: Scraping de site customizado
selectors = {
    'container': '.job-card',
    'titulo': 'h2.job-title',
    'empresa': '.company-name',
    'localizacao': '.location',
    'salario': '.salary',
    'descricao': '.description'
}
jobs = scraper.scrape_website('https://exemplo.com/vagas', selectors)
```

## Tecnologias Utilizadas

| Tecnologia | Uso |
|------------|-----|
| Python 3.11+ | Linguagem principal |
| BeautifulSoup4 | Web Scraping e parsing HTML |
| Requests | Requisicoes HTTP |
| scikit-learn | Machine Learning (Naive Bayes) |
| Pandas | Processamento de dados |
| smtplib | Envio de e-mails SMTP |

## Solucao de Problemas

**Fish Shell - erro ao ativar venv:**
```fish
# Use o arquivo especifico do Fish:
source venv/bin/activate.fish
```

**Erro "externally-managed-environment" no Arch/Garuda:**
```bash
# Use o pip do ambiente virtual:
./venv/bin/pip install -r requirements.txt
```

**Erro de importacao de modulos:**
```bash
# Verifique se esta no diretorio correto
cd /caminho/para/agente-oportunidades

# Use o Python do ambiente virtual
./venv/bin/python main.py
```

**Erro de conexao com APIs:**
- Verifique sua conexao com a internet
- O agente usara dados de demonstracao automaticamente

**E-mail nao envia:**
- Verifique as credenciais no arquivo `.env`
- Para Gmail, use a "Senha de App", nao sua senha normal

## Licenca

Este projeto foi criado para fins educacionais e demonstracao de portfolio.
