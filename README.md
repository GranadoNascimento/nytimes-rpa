# NYTimes RPA – REFramework Python

## Objetivo

Automação desenvolvida em Python utilizando arquitetura baseada em REFramework para extração de notícias do site do New York Times.

A automação:
- realiza pesquisas por frase
- aplica filtros por seção/categoria
- ordena por notícias mais recentes
- valida período de meses configurado
- extrai informações das notícias
- baixa imagens
- gera arquivo Excel consolidado

---

# Arquitetura

O projeto foi estruturado seguindo conceitos do REFramework:

```text
INIT
↓
GET TRANSACTION DATA
↓
PROCESS TRANSACTION
↓
END PROCESS
```

## Estrutura das etapas

### INIT

Responsável por:
- carregar configurações
- iniciar browser Playwright
- criar contexto da automação

Arquivo:

```text
app/init.py
```

---

### GET TRANSACTION DATA

Responsável por:
- abrir NYTimes
- pesquisar frase
- aplicar filtros
- validar período de meses
- clicar em “Show More”
- coletar notícias

Arquivo:

```text
app/get_transaction.py
```

---

### PROCESS TRANSACTION

Responsável por:
- processar cada notícia
- contar ocorrências da frase
- identificar valores monetários
- baixar imagem
- preparar saída para Excel

Arquivo:

```text
app/process.py
```

---

### END PROCESS

Responsável por:
- gerar Excel final
- finalizar automação

Arquivo:

```text
app/end.py
```

---

# Estrutura de Pastas

```text
nytimes-rpa/
│
├── app/
│   ├── init.py
│   ├── get_transaction.py
│   ├── process.py
│   ├── end.py
│   └── utils.py
│
├── Data/
│   ├── Input/
│   │   └── Config.xlsx
│   │
│   ├── Output/
│   │   ├── noticias.xlsx
│   │   └── Images/
│   │
│   └── Temp/
│
├── main.py
├── requirements.txt
├── Dockerfile
└── README.md
```

---

# Configuração

O arquivo:

```text
Data/Input/Config.xlsx
```

possui os parâmetros da automação.

## Parâmetros

| Campo | Descrição |
|---|---|
| BaseUrl | URL base do NYTimes |
| SearchPhrase | Frase pesquisada |
| Sections | Categorias/seções |
| Months | Quantidade de meses |
| MaxResults | Limite máximo de notícias |
| ImagesFolder | Pasta para salvar imagens |
| OutputExcelPath | Caminho do Excel |

---

# Regra de Months

A automação utiliza regra por mês calendário:

| Valor | Resultado |
|---|---|
| 0 ou 1 | Apenas mês atual |
| 2 | Mês atual + anterior |
| 3 | Mês atual + dois anteriores |

Exemplo:

Se o mês atual for Maio/2026:

```text
Months = 3
```

A automação considera:
- Maio/2026
- Abril/2026
- Março/2026

---

# Dados Extraídos

A automação gera:

| Campo |
|---|
| title |
| date |
| description |
| image_name |
| phrase_count |
| contains_money |
| url |

---

# Validação de Valores Monetários

A automação identifica padrões como:

```text
$11
US$ 111.111,11
11 dollars
11 usd
```

---

# Download de Imagens

As imagens são baixadas automaticamente para:

```text
Data/Output/Images
```

---

# Execução Local

## Criar ambiente virtual

```bash
python -m venv venv
```

---

## Ativar ambiente

### Windows

```bash
venv\Scripts\activate
```

### Linux / WSL2

```bash
source venv/bin/activate
```

---

## Instalar dependências

```bash
pip install -r requirements.txt
```

---

## Instalar Playwright

```bash
playwright install
```

---

## Executar automação

```bash
python main.py
```

---

# Docker

## Build da imagem

```bash
docker build -t nytimes-rpa .
```

---

## Executar container

### Windows PowerShell

```bash
docker run --rm -v ${PWD}/Data:/app/Data nytimes-rpa
```

### Linux / WSL2

```bash
docker run --rm -v $(pwd)/Data:/app/Data nytimes-rpa
```

---

# Output

Após execução:

## Excel

```text
Data/Output/noticias.xlsx
```

## Imagens

```text
Data/Output/Images
```

---

# Tecnologias Utilizadas

- Python
- Playwright
- BeautifulSoup
- Pandas
- OpenPyXL
- Docker
- WSL2

---

# Requisitos Atendidos

- Arquitetura REFramework-like
- Pesquisa por frase
- Filtro por seção
- Ordenação por mais recentes
- Regra de meses
- Download de imagens
- Geração de Excel
- Docker
- WSL2

---

# Autor

Adailton Granado Nascimento